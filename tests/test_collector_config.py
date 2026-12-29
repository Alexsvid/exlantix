from pathlib import Path

import pytest

from collector.config import CollectorConfig, ConfigError

EXAMPLE_CONFIG = (
    Path(__file__).resolve().parent.parent
    / "examples"
    / "collector.config.example.json"
)


def test_defaults_are_for_this_vehicle() -> None:
    config = CollectorConfig()
    assert config.battery_capacity_kwh == 40.0
    assert config.fuel_tank_capacity_l == 67.0
    assert config.step_seconds == 300
    assert config.merge_gap_seconds == 300


def test_default_entities_use_prefix() -> None:
    config = CollectorConfig(entity_prefix="exlantix_000001")
    entities = config.resolved_entities()
    assert entities["odometer_km"] == "sensor.exlantix_000001_odometer"
    assert entities["battery_percent"] == "sensor.exlantix_000001_battery_level"
    assert entities["engine_on"] == "binary_sensor.exlantix_000001_engine_running"


def test_entities_can_be_overridden() -> None:
    config = CollectorConfig(
        entity_prefix="car",
        entities={"odometer_km": "sensor.custom_odometer"},
    )
    entities = config.resolved_entities()
    assert entities["odometer_km"] == "sensor.custom_odometer"
    assert entities["battery_percent"] == "sensor.car_battery_level"


def test_token_is_taken_from_environment(tmp_path) -> None:
    path = tmp_path / "collector.json"
    path.write_text(
        '{"ha_url": "http://ha:8123", "db_path": "test.sqlite3"}',
        encoding="utf-8",
    )
    config = CollectorConfig.from_file(path)
    assert config.resolve_token({"EXLANTIX_HA_TOKEN": " secret "}) == "secret"
    with pytest.raises(ConfigError, match="EXLANTIX_HA_TOKEN"):
        config.resolve_token({})


def test_secrets_are_forbidden_in_config(tmp_path) -> None:
    path = tmp_path / "collector.json"
    path.write_text('{"ha_token": "secret"}', encoding="utf-8")
    with pytest.raises(ConfigError, match="Секреты"):
        CollectorConfig.from_file(path)


def test_unknown_key_is_rejected() -> None:
    with pytest.raises(ConfigError, match="Неизвестные ключи"):
        CollectorConfig.from_dict({"unknown": 1})


def test_invalid_url_is_rejected() -> None:
    with pytest.raises(ConfigError, match="ha_url"):
        CollectorConfig(ha_url="homeassistant.local:8123")


def test_bundled_example_config_is_valid() -> None:
    config = CollectorConfig.from_file(EXAMPLE_CONFIG)
    assert config.battery_capacity_kwh == 40.0
    assert config.fuel_tank_capacity_l == 67.0
    assert config.step_seconds == 300
    assert set(config.resolved_entities()) == {
        "odometer_km",
        "battery_percent",
        "fuel_percent",
        "speed_kmh",
        "engine_on",
        "climate_on",
        "climate_auto",
        "charging",
        "plugged",
        "outside_temp_c",
        "cabin_temp_c",
        "set_temp_left_c",
        "set_temp_right_c",
        "climate_fan_speed",
        "steering_wheel_heating",
        "seat_heat_driver",
        "windshield_heating",
        "front_defrost",
        "rear_defrost",
    }
