"""Tests for the Meteocat weather entity coordinator listeners."""

from custom_components.meteocat.weather import MeteocatWeatherEntity


class FakeCoordinator:
    """Minimal coordinator exposing async_add_listener."""

    def __init__(self) -> None:
        self.listeners = []

    def async_add_listener(self, callback):
        self.listeners.append(callback)
        return lambda: None


def make_entity(condition_coordinator, sensor_coordinator, uvi_coordinator):
    """Create a weather entity shell without Home Assistant setup."""
    entity = object.__new__(MeteocatWeatherEntity)
    removed = []
    entity.async_on_remove = removed.append
    entity._condition_coordinator = condition_coordinator
    entity._sensor_coordinator = sensor_coordinator
    entity._uvi_file_coordinator = uvi_coordinator
    entity._handle_coordinator_update = lambda: None
    return entity, removed


def test_weather_entity_listens_to_condition_and_sensor_coordinators():
    """Weather state must be rewritten when condition or sensor data changes."""
    condition = FakeCoordinator()
    sensor = FakeCoordinator()
    uvi = FakeCoordinator()
    entity, removed = make_entity(condition, sensor, uvi)

    entity._subscribe_coordinator_updates()

    assert condition.listeners == [entity._handle_coordinator_update]
    assert sensor.listeners == [entity._handle_coordinator_update]
    assert uvi.listeners == [entity._handle_coordinator_update]
    assert len(removed) == 3


def test_weather_entity_skips_missing_uvi_coordinator():
    """The optional UV coordinator is only subscribed when present."""
    condition = FakeCoordinator()
    sensor = FakeCoordinator()
    entity, removed = make_entity(condition, sensor, None)

    entity._subscribe_coordinator_updates()

    assert condition.listeners == [entity._handle_coordinator_update]
    assert sensor.listeners == [entity._handle_coordinator_update]
    assert len(removed) == 2
