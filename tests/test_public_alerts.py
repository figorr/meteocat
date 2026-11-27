"""Tests for merging API alerts with the public SMP feed."""

import asyncio
from datetime import datetime, timedelta
from types import SimpleNamespace
from zoneinfo import ZoneInfo

from freezegun import freeze_time

import custom_components.meteocat.coordinator as coordinator_module
from custom_components.meteocat.coordinator import MeteocatAlertsRegionCoordinator

TIMEZONE = ZoneInfo("Europe/Madrid")
PERIODS = ("00-06", "06-12", "12-18", "18-00")


def make_region_coordinator():
    """Create a region coordinator without Home Assistant setup."""
    coordinator = object.__new__(MeteocatAlertsRegionCoordinator)
    coordinator.region_id = "11"
    return coordinator


def make_alert(
    meteor, start, end, emission, comment, day, region_periods=PERIODS
):
    """Build an alert in the API/public SMP schema."""
    periodes = [
        {
            "nom": period,
            "afectacions": [
                {
                    "idComarca": 11,
                    "llindar": "Test threshold",
                    "perill": 1,
                    "nivell": 1,
                }
            ]
            if period in region_periods
            else [],
        }
        for period in PERIODS
    ]
    return {
        "estat": {"nom": "Obert"},
        "meteor": {"nom": meteor},
        "avisos": [
            {
                "tipus": "Avís",
                "dataEmisio": emission.isoformat(),
                "dataInici": start.isoformat(),
                "dataFi": end.isoformat(),
                "evolucions": [
                    {
                        "dia": day.isoformat(),
                        "comentari": comment,
                        "periodes": periodes,
                    }
                ],
                "estat": "Vigent",
            }
        ],
    }


def make_payload(alerts):
    """Wrap alerts in the stored alert payload."""
    return {
        "actualitzat": {"dataUpdate": datetime.now(TIMEZONE).isoformat()},
        "dades": alerts,
    }


def test_current_api_alert_wins_over_future_public_alert():
    """A current API alert is preferred over a future public alert."""
    now = datetime.now(TIMEZONE)
    today = now.replace(hour=0, minute=0, second=0, microsecond=0)
    tomorrow = today + timedelta(days=1)
    coordinator = make_region_coordinator()
    api_data = make_payload(
        [
            make_alert(
                "Vent",
                now - timedelta(hours=1),
                now + timedelta(hours=1),
                now - timedelta(hours=2),
                "API current alert",
                today,
            )
        ]
    )
    public_data = make_payload(
        [
            make_alert(
                "Vent",
                tomorrow + timedelta(hours=6),
                tomorrow + timedelta(hours=18),
                now,
                "Public future alert",
                tomorrow,
            )
        ]
    )

    result = coordinator._merge_alert_data(api_data, public_data)

    detail = result["detalles"]["meteor"]["Vent"]
    assert detail["comentario"] == "API current alert"
    assert detail["source"] == "api"
    assert result["sources"] == ["api"]
    assert result["api_alerts"] == 1
    assert result["public_alerts"] == 0


def test_newer_public_alert_wins_for_the_same_period():
    """A newer public emission wins when both sources describe the same alert."""
    now = datetime.now(TIMEZONE)
    today = now.replace(hour=0, minute=0, second=0, microsecond=0)
    start = now - timedelta(hours=1)
    end = now + timedelta(hours=1)
    coordinator = make_region_coordinator()
    api_data = make_payload(
        [
            make_alert(
                "Vent",
                start,
                end,
                now - timedelta(hours=2),
                "Older API version",
                today,
            )
        ]
    )
    public_data = make_payload(
        [
            make_alert(
                "Vent",
                start,
                end,
                now,
                "Newer public version",
                today,
            )
        ]
    )

    result = coordinator._merge_alert_data(api_data, public_data)

    detail = result["detalles"]["meteor"]["Vent"]
    assert detail["comentario"] == "Newer public version"
    assert detail["source"] == "public"
    assert result["sources"] == ["public"]
    assert result["api_alerts"] == 0
    assert result["public_alerts"] == 1


def test_public_alert_is_used_when_api_has_no_data():
    """A public alert is shown when the API cache has no data."""
    now = datetime.now(TIMEZONE)
    today = now.replace(hour=0, minute=0, second=0, microsecond=0)
    tomorrow = today + timedelta(days=1)
    coordinator = make_region_coordinator()
    public_data = make_payload(
        [
            make_alert(
                "Vent",
                tomorrow + timedelta(hours=6),
                tomorrow + timedelta(hours=18),
                now,
                "Public future alert",
                tomorrow,
            )
        ]
    )

    result = coordinator._merge_alert_data(None, public_data)

    detail = result["detalles"]["meteor"]["Vent"]
    assert detail["comentario"] == "Public future alert"
    assert detail["source"] == "public"
    assert result["sources"] == ["public"]
    assert result["api_updated"] is None
    assert result["public_updated"] is not None


def test_expired_public_alert_does_not_hide_current_api_alert():
    """An expired public alert is skipped before the current API alert."""
    now = datetime.now(TIMEZONE)
    today = now.replace(hour=0, minute=0, second=0, microsecond=0)
    coordinator = make_region_coordinator()
    api_data = make_payload(
        [
            make_alert(
                "Vent",
                now - timedelta(minutes=30),
                now + timedelta(hours=1),
                now - timedelta(hours=2),
                "API current alert",
                today,
            )
        ]
    )
    public_data = make_payload(
        [
            make_alert(
                "Vent",
                now - timedelta(hours=3),
                now - timedelta(hours=2),
                now,
                "Expired public alert",
                today,
            )
        ]
    )

    result = coordinator._merge_alert_data(api_data, public_data)

    detail = result["detalles"]["meteor"]["Vent"]
    assert detail["comentario"] == "API current alert"
    assert detail["source"] == "api"


def test_expired_public_alert_closes_region():
    """An expired public alert leaves the region in the closed state."""
    now = datetime.now(TIMEZONE)
    today = now.replace(hour=0, minute=0, second=0, microsecond=0)
    coordinator = make_region_coordinator()
    public_data = make_payload(
        [
            make_alert(
                "Vent",
                now - timedelta(hours=3),
                now - timedelta(hours=2),
                now,
                "Expired public alert",
                today,
            )
        ]
    )

    result = coordinator._merge_alert_data(None, public_data)

    assert result["activas"] == 0
    assert result["estado"] == "Tancat"
    assert result["detalles"]["meteor"] == {}
    assert result["sources"] == []
    assert result["api_alerts"] == 0
    assert result["public_alerts"] == 0


def test_region_reports_mixed_sources():
    """The region sensor metadata reflects alerts selected from both sources."""
    now = datetime.now(TIMEZONE)
    today = now.replace(hour=0, minute=0, second=0, microsecond=0)
    tomorrow = today + timedelta(days=1)
    coordinator = make_region_coordinator()
    api_data = make_payload(
        [
            make_alert(
                "Vent",
                now - timedelta(hours=1),
                now + timedelta(hours=1),
                now - timedelta(hours=2),
                "API current alert",
                today,
            )
        ]
    )
    public_data = make_payload(
        [
            make_alert(
                "Neu",
                tomorrow + timedelta(hours=6),
                tomorrow + timedelta(hours=18),
                now,
                "Public future alert",
                tomorrow,
            )
        ]
    )

    result = coordinator._merge_alert_data(api_data, public_data)

    assert result["sources"] == ["api", "public"]
    assert result["api_alerts"] == 1
    assert result["public_alerts"] == 1
    assert result["api_updated"] is not None
    assert result["public_updated"] is not None
    assert result["detalles"]["meteor"]["Vent"]["source"] == "api"
    assert result["detalles"]["meteor"]["Neu"]["source"] == "public"


def test_force_bypasses_public_feed_cache(monkeypatch):
    """A forced fetch ignores the shared five-minute public feed cache."""

    class FakeResponse:
        status = 200

        async def __aenter__(self):
            return self

        async def __aexit__(self, *args):
            return False

        def raise_for_status(self):
            return None

        async def json(self, content_type=None):
            return [{"meteor": {"nom": "Vent"}}]

    class FakeSession:
        def __init__(self):
            self.calls = 0

        def get(self, *args, **kwargs):
            self.calls += 1
            return FakeResponse()

    session = FakeSession()
    hass = SimpleNamespace(data={})
    monkeypatch.setattr(
        coordinator_module,
        "async_get_clientsession",
        lambda hass: session,
    )

    async def scenario():
        first = await coordinator_module._async_fetch_public_alerts(hass)
        cached = await coordinator_module._async_fetch_public_alerts(hass)
        forced = await coordinator_module._async_fetch_public_alerts(hass, force=True)
        return first, cached, forced

    first, cached, forced = asyncio.run(scenario())

    assert first is cached
    assert forced is not first
    assert session.calls == 8

    status = coordinator_module.get_public_feed_status(hass)
    assert status["status"] == "ok"
    assert status["last_result"] == "ok"
    assert status["consecutive_failures"] == 0


def test_region_window_uses_only_comarca_periods():
    """The badge window uses the periods affecting the configured region."""
    now = datetime.now(TIMEZONE)
    today = now.replace(hour=0, minute=0, second=0, microsecond=0)
    tomorrow = today + timedelta(days=1)
    coordinator = make_region_coordinator()
    data = make_payload(
        [
            make_alert(
                "Vent",
                now - timedelta(hours=1),
                tomorrow + timedelta(hours=23),
                now - timedelta(hours=2),
                "Regional window test",
                tomorrow,
                region_periods=("06-12", "12-18"),
            )
        ]
    )

    result = coordinator._process_alerts_data(data)
    detail = result["detalles"]["meteor"]["Vent"]
    expected_start, _ = coordinator._convert_period_to_local_datetimes(
        "06-12", tomorrow.date().isoformat()
    )
    _, expected_end = coordinator._convert_period_to_local_datetimes(
        "12-18", tomorrow.date().isoformat()
    )

    assert detail["inicio_comarca"] == expected_start
    assert detail["fin_comarca"] == expected_end
    assert detail["inicio"] != detail["inicio_comarca"]
    assert detail["fin"] != detail["fin_comarca"]


def test_all_404_is_healthy_and_reports_no_alerts(monkeypatch):
    """404 responses mean no alerts and must not degrade the feed."""

    class FakeResponse:
        status = 404

        async def __aenter__(self):
            return self

        async def __aexit__(self, *args):
            return False

    class FakeSession:
        def get(self, *args, **kwargs):
            return FakeResponse()

    hass = SimpleNamespace(data={})
    monkeypatch.setattr(
        coordinator_module,
        "async_get_clientsession",
        lambda hass: FakeSession(),
    )

    result = asyncio.run(coordinator_module._async_fetch_public_alerts(hass))
    status = coordinator_module.get_public_feed_status(hass)

    assert result is not None
    assert result["dades"] == []
    assert status["status"] == "ok"
    assert status["last_result"] == "no_alerts"
    assert status["last_http_status"] == 404
    assert status["consecutive_failures"] == 0
    assert status["alerts"] == 0


@freeze_time("2026-11-28 00:30:00+01:00")
def test_public_feed_includes_yesterday_tail(monkeypatch):
    """The previous day's feed is read while the new day's file is unavailable."""

    class FakeResponse:
        def __init__(self, status, payload=None):
            self.status = status
            self._payload = payload or []

        async def __aenter__(self):
            return self

        async def __aexit__(self, *args):
            return False

        def raise_for_status(self):
            return None

        async def json(self, content_type=None):
            return self._payload

    class FakeSession:
        def __init__(self):
            self.urls = []

        def get(self, url, *args, **kwargs):
            self.urls.append(url)
            if "20261127" in url:
                return FakeResponse(200, [{"meteor": {"nom": "Vent"}}])
            return FakeResponse(404)

    session = FakeSession()
    hass = SimpleNamespace(data={})
    monkeypatch.setattr(
        coordinator_module,
        "async_get_clientsession",
        lambda hass: session,
    )

    result = asyncio.run(coordinator_module._async_fetch_public_alerts(hass))

    assert result is not None
    assert result["dades"] == [{"meteor": {"nom": "Vent"}}]
    assert any("20261127" in url for url in session.urls)
    assert any("20261128" in url for url in session.urls)


def test_public_feed_failure_marks_status_degraded(monkeypatch):
    """Technical failures degrade the feed status without turning 404 into an error."""

    class FailingSession:
        def get(self, *args, **kwargs):
            raise TimeoutError("feed unavailable")

    hass = SimpleNamespace(data={})
    monkeypatch.setattr(
        coordinator_module,
        "async_get_clientsession",
        lambda hass: FailingSession(),
    )

    result = asyncio.run(coordinator_module._async_fetch_public_alerts(hass))
    status = coordinator_module.get_public_feed_status(hass)

    assert result is None
    assert status["status"] == "degraded"
    assert status["last_result"] == "error"
    assert status["consecutive_failures"] == 1
    assert "feed unavailable" in status["last_error"]
    assert status["http_statuses"] == [None, None, None, None]
