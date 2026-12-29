"""Модели данных коллектора."""

from __future__ import annotations

from dataclasses import dataclass, fields
from typing import Any


@dataclass(frozen=True)
class StateEvent:
    """Сырое состояние одной сущности HA в момент времени."""

    entity_id: str
    ts: float
    state: str
    attributes: dict[str, Any] | None = None


@dataclass(frozen=True)
class Snapshot:
    """Нормализованный снимок телеметрии на 5-минутной сетке."""

    ts: float
    odometer_km: float | None = None
    battery_percent: float | None = None
    fuel_percent: float | None = None
    speed_kmh: float | None = None
    engine_on: bool | None = None
    climate_on: bool | None = None
    climate_auto: bool | None = None
    charging: bool | None = None
    plugged: bool | None = None
    outside_temp_c: float | None = None
    cabin_temp_c: float | None = None
    set_temp_left_c: float | None = None
    set_temp_right_c: float | None = None
    climate_fan_speed: float | None = None
    steering_wheel_heating: bool | None = None
    seat_heat_driver: float | None = None
    windshield_heating: bool | None = None
    front_defrost: bool | None = None
    rear_defrost: bool | None = None


@dataclass(frozen=True)
class Trip:
    """Поездка, выделенная по приростам одометра."""

    start_ts: float
    end_ts: float
    distance_km: float
    start_odometer_km: float
    end_odometer_km: float

    @property
    def duration_min(self) -> float:
        return max(0.0, (self.end_ts - self.start_ts) / 60.0)

    @property
    def average_speed_kmh(self) -> float | None:
        duration_h = (self.end_ts - self.start_ts) / 3600.0
        if duration_h <= 0.0:
            return None
        return self.distance_km / duration_h


#: Поля ``Snapshot``, которые приходят из HA числами.
NUMERIC_FIELDS: frozenset[str] = frozenset(
    {
        "odometer_km",
        "battery_percent",
        "fuel_percent",
        "speed_kmh",
        "outside_temp_c",
        "cabin_temp_c",
        "set_temp_left_c",
        "set_temp_right_c",
        "climate_fan_speed",
        "seat_heat_driver",
    }
)

#: Поля ``Snapshot``, которые приходят из HA как on/off.
BOOLEAN_FIELDS: frozenset[str] = frozenset(
    {
        "engine_on",
        "climate_on",
        "climate_auto",
        "charging",
        "plugged",
        "steering_wheel_heating",
        "windshield_heating",
        "front_defrost",
        "rear_defrost",
    }
)

#: Все поля снимка, кроме времени.
SNAPSHOT_FIELDS: tuple[str, ...] = tuple(
    field.name for field in fields(Snapshot) if field.name != "ts"
)

assert set(SNAPSHOT_FIELDS) == NUMERIC_FIELDS | BOOLEAN_FIELDS

#: Соответствие полей и стандартных entity_id Exlantix для английской локали.
#: При других именах/локали их можно переопределить в ``entities`` конфига.
DEFAULT_ENTITY_SUFFIXES: dict[str, tuple[str, str]] = {
    "odometer_km": ("sensor", "odometer"),
    "battery_percent": ("sensor", "battery_level"),
    "fuel_percent": ("sensor", "fuel_level"),
    "speed_kmh": ("sensor", "speed"),
    "engine_on": ("binary_sensor", "engine_running"),
    "climate_on": ("binary_sensor", "climate_control"),
    "climate_auto": ("binary_sensor", "climate_auto_mode"),
    "charging": ("binary_sensor", "charging"),
    "plugged": ("binary_sensor", "charge_cable_connected"),
    "outside_temp_c": ("sensor", "outside_temperature"),
    "cabin_temp_c": ("sensor", "cabin_temperature"),
    "set_temp_left_c": ("sensor", "climate_set_temperature_left"),
    "set_temp_right_c": ("sensor", "climate_set_temperature_right"),
    "climate_fan_speed": ("sensor", "climate_fan_speed"),
    "steering_wheel_heating": ("binary_sensor", "steering_wheel_heating"),
    "seat_heat_driver": ("sensor", "driver_seat_heating_level"),
    "windshield_heating": ("binary_sensor", "windshield_heating"),
    "front_defrost": ("binary_sensor", "front_windshield_defroster"),
    "rear_defrost": ("binary_sensor", "rear_window_defroster"),
}
