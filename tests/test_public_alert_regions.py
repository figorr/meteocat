"""Tests for public alert feed deduplication and per-region counts."""

from custom_components.meteocat.coordinator import _public_alert_key
from custom_components.meteocat.sensor import _count_region_alerts


def make_alert(
    meteor: str = "Vent",
    regions: tuple = (11,),
    day: str = "2026-12-11",
    period: str = "06-12",
    tipus: str = "Avis",
) -> dict:
    return {
        "meteor": {"nom": meteor},
        "estat": {"nom": "Obert"},
        "avisos": [
            {
                "tipus": tipus,
                "dataInici": f"{day}T06:00Z",
                "dataFi": f"{day}T23:59Z",
                "evolucions": [
                    {
                        "dia": f"{day}T00:00Z",
                        "periodes": [
                            {
                                "nom": period,
                                "afectacions": [
                                    {"idComarca": region} for region in regions
                                ],
                            }
                        ],
                    }
                ],
            }
        ],
    }


def test_public_alert_key_deduplicates_the_same_episode():
    assert _public_alert_key(make_alert()) == _public_alert_key(make_alert())


def test_public_alert_key_keeps_distinct_periods():
    assert _public_alert_key(make_alert(period="06-12")) != _public_alert_key(
        make_alert(period="12-18")
    )


def test_public_alert_key_keeps_distinct_meteors():
    assert _public_alert_key(make_alert(meteor="Vent")) != _public_alert_key(
        make_alert(meteor="Neu")
    )


def test_region_counts_multiple_entries_for_the_same_meteor():
    alerts = [make_alert(period="06-12"), make_alert(period="12-18")]
    assert _count_region_alerts(alerts, 11) == (2, 1)


def test_region_counts_distinct_meteors():
    alerts = [make_alert(meteor="Vent"), make_alert(meteor="Neu")]
    assert _count_region_alerts(alerts, 11) == (2, 2)


def test_region_ignores_other_comarques():
    assert _count_region_alerts([make_alert(regions=(5, 8))], 11) == (0, 0)


def test_region_accepts_string_ids():
    assert _count_region_alerts([make_alert(regions=("11",))], "11") == (1, 1)


def test_region_handles_missing_fields():
    assert _count_region_alerts([{}, None], 11) == (0, 0)


def test_region_handles_string_meteor():
    alert = make_alert()
    alert["meteor"] = "Vent"
    assert _count_region_alerts([alert], 11) == (1, 1)
