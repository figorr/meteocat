"""Tests for regional alert processing."""

from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

from freezegun import freeze_time

from custom_components.meteocat.coordinator import MeteocatAlertsRegionCoordinator

TIMEZONE = ZoneInfo("Europe/Madrid")
PERIODS = ("00-06", "06-12", "12-18", "18-00")


def make_region_coordinator():
    """Create a region coordinator without Home Assistant setup."""
    coordinator = object.__new__(MeteocatAlertsRegionCoordinator)
    coordinator.region_id = "1"
    return coordinator


def make_alert_data(start, end, meteor="Vent"):
    """Build alert cache data with an affected period for the current day."""
    now = datetime.now(TIMEZONE)
    day = now.replace(hour=0, minute=0, second=0, microsecond=0)
    periods = [
        {
            "nom": period,
            "afectacions": [
                {
                    "idComarca": 1,
                    "llindar": "Test threshold",
                    "perill": 1,
                    "nivell": 1,
                }
            ],
        }
        for period in PERIODS
    ]
    return {
        "actualitzat": {"dataUpdate": now.isoformat()},
        "dades": [
            {
                "estat": {"nom": "Obert"},
                "meteor": {"nom": meteor},
                "avisos": [
                    {
                        "dataInici": start.isoformat(),
                        "dataFi": end.isoformat(),
                        "evolucions": [
                            {
                                "dia": day.isoformat(),
                                "comentari": "Test alert",
                                "periodes": periods,
                            }
                        ],
                        "estat": "Vigent",
                    }
                ],
            }
        ],
    }


def test_expired_alert_is_not_processed():
    """An alert whose end time has passed is no longer active."""
    now = datetime.now(TIMEZONE)
    coordinator = make_region_coordinator()
    data = make_alert_data(
        now - timedelta(hours=2),
        now - timedelta(hours=1),
    )

    result = coordinator._process_alerts_data(data)

    assert result["activas"] == 0
    assert result["estado"] == "Tancat"
    assert result["detalles"]["meteor"] == {}


def test_active_alert_is_processed():
    """An alert inside its start and end window remains active."""
    now = datetime.now(TIMEZONE)
    coordinator = make_region_coordinator()
    data = make_alert_data(
        now - timedelta(hours=1),
        now + timedelta(hours=1),
    )

    result = coordinator._process_alerts_data(data)

    assert result["activas"] == 1
    assert "Vent" in result["detalles"]["meteor"]


def test_future_alert_is_processed():
    """An upcoming alert remains visible before its start time."""
    now = datetime.now(TIMEZONE)
    coordinator = make_region_coordinator()
    data = make_alert_data(
        now + timedelta(hours=1),
        now + timedelta(hours=2),
    )

    result = coordinator._process_alerts_data(data)

    assert result["activas"] == 1
    assert "Vent" in result["detalles"]["meteor"]


def test_period_end_stops_one_minute_before_next_boundary():
    """Periods end at :59, matching the inclusive SMP interval."""
    coordinator = make_region_coordinator()

    start, end = coordinator._convert_period_to_local_datetimes(
        "06-12", "2026-11-22"
    )
    assert start == datetime(2026, 11, 22, 7, 0, tzinfo=TIMEZONE)
    assert end == datetime(2026, 11, 22, 12, 59, tzinfo=TIMEZONE)

    start, end = coordinator._convert_period_to_local_datetimes(
        "18-00", "2026-11-22"
    )
    assert start == datetime(2026, 11, 22, 19, 0, tzinfo=TIMEZONE)
    assert end == datetime(2026, 11, 23, 0, 59, tzinfo=TIMEZONE)


def make_previous_day_tail_alert_data():
    """Build the last period of the previous day crossing midnight."""
    periods = [
        {
            "nom": period,
            "afectacions": [
                {
                    "idComarca": 1,
                    "llindar": "Test threshold",
                    "perill": 1,
                    "nivell": 1,
                }
            ]
            if period == "18-00"
            else [],
        }
        for period in PERIODS
    ]
    return {
        "actualitzat": {"dataUpdate": "2026-11-25T23:00:00+00:00"},
        "dades": [
            {
                "estat": {"nom": "Obert"},
                "meteor": {"nom": "Vent"},
                "avisos": [
                    {
                        "dataInici": "2026-11-25T18:00:00+01:00",
                        "dataFi": "2026-11-26T11:59:00+01:00",
                        "evolucions": [
                            {
                                "dia": "2026-11-25T00:00:00+00:00",
                                "comentari": "Previous day tail",
                                "periodes": periods,
                            }
                        ],
                        "estat": "Vigent",
                    }
                ],
            }
        ],
    }


@freeze_time("2026-11-26 00:12:00+01:00")
def test_previous_day_cross_midnight_period_remains_active():
    """The 18-00 period remains active until 00:59 local."""
    coordinator = make_region_coordinator()

    result = coordinator._process_alerts_data(make_previous_day_tail_alert_data())

    assert result["activas"] == 1
    assert result["detalles"]["meteor"]["Vent"]["fecha"] == "2026-11-25"


@freeze_time("2026-11-26 01:00:00+01:00")
def test_previous_day_cross_midnight_period_closes_at_one():
    """The previous-day tail no longer contributes after 01:00 local."""
    coordinator = make_region_coordinator()

    result = coordinator._process_alerts_data(make_previous_day_tail_alert_data())

    assert result["activas"] == 0
    assert result["detalles"]["meteor"] == {}


@freeze_time("2026-11-25 18:00:00+01:00")
def test_12_18_period_remains_active_at_1800():
    """The 12-18 UTC period remains active until 18:59 local."""
    now = datetime.now(TIMEZONE)
    coordinator = make_region_coordinator()
    data = make_alert_data(now - timedelta(hours=1), now + timedelta(hours=6))

    result = coordinator._process_alerts_data(data)

    assert result["detalles"]["meteor"]["Vent"]["periodo"] == "13:00 - 18:59"


@freeze_time("2026-11-25 18:59:00+01:00")
def test_12_18_period_remains_active_at_1859():
    """The 12-18 UTC period is still active at 18:59 local."""
    now = datetime.now(TIMEZONE)
    coordinator = make_region_coordinator()
    data = make_alert_data(now - timedelta(hours=1), now + timedelta(hours=6))

    result = coordinator._process_alerts_data(data)

    assert result["detalles"]["meteor"]["Vent"]["periodo"] == "13:00 - 18:59"


@freeze_time("2026-11-25 19:00:00+01:00")
def test_18_00_period_takes_over_at_1900():
    """The 12-18 period is discarded and 18-00 becomes active at 19:00."""
    now = datetime.now(TIMEZONE)
    coordinator = make_region_coordinator()
    data = make_alert_data(now - timedelta(hours=1), now + timedelta(hours=6))

    result = coordinator._process_alerts_data(data)

    assert result["detalles"]["meteor"]["Vent"]["periodo"] == "19:00 - 00:59"
