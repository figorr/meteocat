"""Tests for Meteocat estatCel to Home Assistant condition mapping."""

from datetime import datetime, timezone

import pytest

from custom_components.meteocat.condition import get_condition_from_statcel
from custom_components.meteocat.const import CONDITION_MAPPING
from custom_components.meteocat.coordinator import (
    DailyForecastCoordinator,
    get_condition_from_code,
)

VALID_HA_CONDITIONS = {
    "clear-night",
    "cloudy",
    "exceptional",
    "fog",
    "hail",
    "lightning",
    "lightning-rainy",
    "partlycloudy",
    "pouring",
    "rainy",
    "snowy",
    "snowy-rainy",
    "sunny",
    "windy",
    "windy-variant",
}

# All estatCel codes listed in Meteocat's symbols.json.
ALL_METEOCAT_CODES = set(range(1, 14)) | set(range(20, 33))

EXPECTED_CODES = {
    1: "sunny",
    2: "partlycloudy",
    3: "partlycloudy",
    4: "cloudy",
    5: "rainy",
    6: "rainy",
    7: "pouring",
    8: "lightning-rainy",
    9: "hail",
    10: "snowy",
    11: "fog",
    12: "fog",
    13: "snowy",
    20: "cloudy",
    21: "cloudy",
    22: "fog",
    23: "rainy",
    24: "lightning-rainy",
    25: "hail",
    26: "snowy",
    27: "snowy",
    28: "snowy",
    29: "snowy-rainy",
    30: "snowy-rainy",
    31: "rainy",
    32: "rainy",
}


def test_condition_mapping_uses_only_valid_home_assistant_conditions():
    """Every mapped condition must be a valid Home Assistant weather condition."""
    assert set(CONDITION_MAPPING) <= VALID_HA_CONDITIONS


def test_condition_mapping_has_no_duplicate_codes():
    """Each Meteocat estatCel code must belong to exactly one condition."""
    seen: dict[int, str] = {}
    duplicates: dict[int, list[str]] = {}
    for condition, codes in CONDITION_MAPPING.items():
        for code in codes:
            if code in seen:
                duplicates.setdefault(code, [seen[code]]).append(condition)
            seen[code] = condition
    assert duplicates == {}
    assert len(seen) == sum(len(codes) for codes in CONDITION_MAPPING.values())


def test_condition_mapping_covers_all_meteocat_codes():
    """No Meteocat estatCel code may be missing from the mapping."""
    mapped_codes = {code for codes in CONDITION_MAPPING.values() for code in codes}
    assert mapped_codes == ALL_METEOCAT_CODES


@pytest.mark.parametrize(("code", "expected"), sorted(EXPECTED_CODES.items()))
def test_get_condition_from_code_for_all_codes(code, expected):
    """Every estatCel code maps to the expected condition."""
    assert get_condition_from_code(code) == expected
    assert get_condition_from_code(str(code)) == expected


def test_get_condition_from_code_handles_invalid_values():
    """Missing or non-numeric codes return unknown."""
    assert get_condition_from_code(None) == "unknown"
    assert get_condition_from_code("") == "unknown"
    assert get_condition_from_code("abc") == "unknown"
    assert get_condition_from_code(-1) == "unknown"
    assert get_condition_from_code(True) == "unknown"
    assert get_condition_from_code(99) == "unknown"


@pytest.mark.parametrize(("code", "expected"), sorted(EXPECTED_CODES.items()))
def test_get_condition_from_statcel_day_for_all_codes(monkeypatch, code, expected):
    """Daytime conditions match the expected mapping for every code."""
    monkeypatch.setattr(
        "custom_components.meteocat.condition.is_night", lambda *_: False
    )
    result = get_condition_from_statcel(
        code,
        datetime(2026, 12, 20, 12, tzinfo=timezone.utc),
        location=None,
        is_hourly=True,
    )
    assert result == {"condition": expected, "icon": None}


def test_get_condition_from_statcel_clear_night(monkeypatch):
    """Clear sky code 1 becomes clear-night at night."""
    monkeypatch.setattr(
        "custom_components.meteocat.condition.is_night", lambda *_: True
    )
    result = get_condition_from_statcel(
        1,
        datetime(2026, 12, 20, 23, tzinfo=timezone.utc),
        location=None,
    )
    assert result == {"condition": "clear-night", "icon": None}


def test_get_condition_from_statcel_accepts_strings_and_lists(monkeypatch):
    """String/list codes are normalized without losing valid conditions."""
    monkeypatch.setattr(
        "custom_components.meteocat.condition.is_night", lambda *_: False
    )
    assert get_condition_from_statcel("8", datetime.now(timezone.utc), None) == {
        "condition": "lightning-rainy",
        "icon": None,
    }
    assert get_condition_from_statcel(["29"], datetime.now(timezone.utc), None) == {
        "condition": "snowy-rainy",
        "icon": None,
    }
    assert get_condition_from_statcel([30, 29], datetime.now(timezone.utc), None) == {
        "condition": "snowy-rainy",
        "icon": None,
    }


def test_get_condition_from_statcel_unknown_values(monkeypatch):
    """None, invalid or unmapped values return unknown."""
    monkeypatch.setattr(
        "custom_components.meteocat.condition.is_night", lambda *_: False
    )
    now = datetime.now(timezone.utc)
    assert get_condition_from_statcel(None, now, None) == {
        "condition": "unknown",
        "icon": None,
    }
    assert get_condition_from_statcel("abc", now, None) == {
        "condition": "unknown",
        "icon": None,
    }
    assert get_condition_from_statcel(-1, now, None) == {
        "condition": "unknown",
        "icon": None,
    }


def test_daily_forecast_uses_valid_snowy_rainy_condition():
    """Daily forecast code 29 (sleet shower) produces snowy-rainy, not snow-rainy."""
    coordinator = object.__new__(DailyForecastCoordinator)
    forecast = coordinator.parse_forecast(
        {
            "data": "2026-12-20T00:00:00Z",
            "variables": {
                "estatCel": {"valor": 29},
                "tmax": {"valor": "10.0"},
                "tmin": {"valor": "2.0"},
                "precipitacio": {"valor": "1.5"},
            },
        }
    )
    assert forecast["condition"] == "snowy-rainy"
    assert forecast["temperature_max"] == 10.0
    assert forecast["temperature_min"] == 2.0


def test_daily_forecast_missing_condition_returns_unknown():
    """A daily entry without estatCel must not raise and returns unknown."""
    coordinator = object.__new__(DailyForecastCoordinator)
    forecast = coordinator.parse_forecast(
        {
            "data": "2026-12-20T00:00:00Z",
            "variables": {
                "tmax": {"valor": 10.0},
                "tmin": {"valor": 2.0},
                "precipitacio": {"valor": 0.0},
            },
        }
    )
    assert forecast["condition"] == "unknown"
