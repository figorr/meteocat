"""Tests for local/UTC datetime handling in the Meteocat integration."""

from datetime import UTC, date, datetime, timedelta

import custom_components.meteocat.coordinator as coordinator_module
from custom_components.meteocat.coordinator import (
    MeteocatConditionCoordinator,
    MeteocatUviFileCoordinator,
    _current_moon_cycle,
    _next_moon_phase_dates,
    _serialize_sun_events,
)
from custom_components.meteocat.helpers import parse_api_datetime
from solarmoonpy.moon import moon_rise_set_local

TIMEZONE = coordinator_module.TIMEZONE


def make_condition_coordinator():
    """Create a condition coordinator without Home Assistant setup."""
    coordinator = object.__new__(MeteocatConditionCoordinator)
    coordinator.location = None
    return coordinator


def make_hourly_payload(days: dict[str, dict[int, int]]) -> dict:
    """Build a minimal hourly forecast payload keyed by UTC hour."""
    return {
        "dies": [
            {
                "data": f"{day}Z",
                "variables": {
                    "estatCel": {
                        "valors": [
                            {
                                "data": f"{day}T{hour:02d}:00Z",
                                "valor": value,
                            }
                            for hour, value in hours.items()
                        ]
                    }
                },
            }
            for day, hours in days.items()
        ]
    }


def make_uvi_payload() -> dict:
    """Build a minimal UVI payload with two local days."""
    return {
        "uvi": [
            {
                "date": "2026-11-27",
                "hours": [
                    {"hour": 23, "uvi": 9, "uvi_clouds": 8},
                ],
            },
            {
                "date": "2026-11-28",
                "hours": [
                    {"hour": 0, "uvi": 1, "uvi_clouds": 0},
                ],
            },
        ]
    }


def test_parse_api_datetime_preserves_offsets():
    """Existing offsets are preserved and naive values are assumed UTC."""
    parsed = parse_api_datetime("2026-11-27T12:00:00+02:00")
    assert parsed is not None
    assert parsed.utcoffset() == timedelta(hours=2)

    parsed = parse_api_datetime("2026-11-27T12:00:00Z")
    assert parsed is not None
    assert parsed.tzinfo is UTC

    parsed = parse_api_datetime("2026-11-27T12:00:00")
    assert parsed is not None
    assert parsed.tzinfo is UTC

    assert parse_api_datetime("not-a-date") is None
    assert parse_api_datetime(None) is None


def test_condition_uses_current_midnight_in_winter(monkeypatch):
    """At 00:30 local the condition must come from today, not tomorrow."""
    coordinator = make_condition_coordinator()
    payload = make_hourly_payload(
        {
            "2026-11-27": {23: 1},
            "2026-11-28": {23: 2},
        }
    )
    monkeypatch.setattr(
        coordinator_module,
        "get_condition_from_statcel",
        lambda code, current_time, **kwargs: {"condition": f"code-{code}"},
    )

    result = coordinator._get_condition_for_current_hour(
        payload,
        datetime(2026, 11, 28, 0, 30, tzinfo=TIMEZONE),
    )

    assert result["condition"] == "code-1"
    assert result["date"] == "2026-11-28"
    assert result["hour"] == 0


def test_condition_uses_current_midnight_in_summer(monkeypatch):
    """In summer the 00:00-01:59 local window belongs to today's UTC tail."""
    coordinator = make_condition_coordinator()
    payload = make_hourly_payload(
        {
            "2026-07-14": {23: 3},
            "2026-07-15": {23: 4},
        }
    )
    monkeypatch.setattr(
        coordinator_module,
        "get_condition_from_statcel",
        lambda code, current_time, **kwargs: {"condition": f"code-{code}"},
    )

    result = coordinator._get_condition_for_current_hour(
        payload,
        datetime(2026, 7, 15, 1, 30, tzinfo=TIMEZONE),
    )

    assert result["condition"] == "code-3"
    assert result["date"] == "2026-07-15"
    assert result["hour"] == 1


def test_condition_handles_dst_fall_back(monkeypatch):
    """The repeated 02:00 local hour must match the correct UTC instant."""
    coordinator = make_condition_coordinator()
    payload = make_hourly_payload({"2026-10-25": {0: 5, 1: 6}})
    monkeypatch.setattr(
        coordinator_module,
        "get_condition_from_statcel",
        lambda code, current_time, **kwargs: {"condition": f"code-{code}"},
    )

    result = coordinator._get_condition_for_current_hour(
        payload,
        datetime(2026, 10, 25, 1, 30, tzinfo=UTC),
    )

    assert result["condition"] == "code-6"
    assert result["date"] == "2026-10-25"
    assert result["hour"] == 2


def test_uvi_uses_local_date_and_hour():
    """A UTC instant must be converted to the local UVI day and hour."""
    coordinator = object.__new__(MeteocatUviFileCoordinator)

    result = coordinator._get_uv_for_current_hour(
        make_uvi_payload(),
        datetime(2026, 11, 27, 23, 30, tzinfo=UTC),
    )

    assert result == {"hour": 0, "uvi": 1, "uvi_clouds": 0}


def test_moon_events_are_grouped_by_local_date():
    """A moonrise just after local midnight belongs to the new local day."""
    local_date = date(2026, 1, 10)

    rise, _ = moon_rise_set_local(41.3851, 2.1734, local_date, TIMEZONE)

    assert rise is not None
    assert rise.astimezone(TIMEZONE).date() == local_date


def test_next_moon_phase_dates():
    """Next full/new and quarter dates are returned in the local timezone."""
    next_full, next_new, next_first, next_last = _next_moon_phase_dates(
        datetime(2026, 11, 28, 12, 0, tzinfo=TIMEZONE), TIMEZONE
    )

    assert next_full == date(2026, 12, 24)
    # New moon is 2026-12-09 01:53 local, not 2026-12-08.
    assert next_new == date(2026, 12, 9)
    assert next_first == date(2026, 12, 17)
    assert next_last == date(2026, 12, 30)


def test_current_moon_cycle_keeps_the_active_cross_midnight_pair():
    """A moonrise at 21:39 pairs with the next day's 12:30 moonset."""
    now = datetime(2026, 11, 28, 21, 45, tzinfo=TIMEZONE)

    rise, set_ = _current_moon_cycle(41.38197, 1.93564, now, TIMEZONE)

    assert rise is not None and set_ is not None
    assert rise.astimezone(TIMEZONE).strftime("%d/%m %H:%M") == "28/11 21:39"
    assert set_.astimezone(TIMEZONE).strftime("%d/%m %H:%M") == "29/11 12:30"
    assert rise < now < set_


def test_current_moon_cycle_detects_visible_and_upcoming_moons():
    """The helper returns the active cycle or the next one when the moon is down."""
    visible_now = datetime(2026, 11, 28, 3, 0, tzinfo=TIMEZONE)
    rise, set_ = _current_moon_cycle(41.38197, 1.93564, visible_now, TIMEZONE)
    assert rise < visible_now < set_

    below_now = datetime(2026, 11, 28, 18, 0, tzinfo=TIMEZONE)
    rise, set_ = _current_moon_cycle(41.38197, 1.93564, below_now, TIMEZONE)
    assert rise > below_now
    assert set_ > rise


def test_serialize_sun_events():
    """Sun event datetime values become ISO strings; numeric values stay."""
    events = {
        "sunrise": datetime(2026, 11, 28, 7, 55, tzinfo=TIMEZONE),
        "daylight_duration": 9.48,
    }

    result = _serialize_sun_events(events)

    assert result["sunrise"] == "2026-11-28T07:55:00+01:00"
    assert result["daylight_duration"] == 9.48
