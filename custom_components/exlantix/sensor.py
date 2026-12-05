"""Сенсоры телеметрии EXLANTIX ET."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorEntityDescription,
    SensorStateClass,
)
from homeassistant.const import (
    PERCENTAGE,
    UnitOfElectricPotential,
    UnitOfEnergy,
    UnitOfLength,
    UnitOfPower,
    UnitOfPressure,
    UnitOfSpeed,
    UnitOfTemperature,
    UnitOfTime,
)
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from . import ExlantixConfigEntry
from .const import DOMAIN
from .coordinator import ExlantixCoordinator
from .entity import ExlantixEntity
from .esteo.telemetry import Telemetry


@dataclass(frozen=True, kw_only=True)
class ExlantixSensorDescription(SensorEntityDescription):
    """Описание сенсора с функцией извлечения значения."""

    value_fn: Callable[[Telemetry], float | None]


def _tire(side: str) -> Callable[[Telemetry], float | None]:
    return lambda telemetry: telemetry.tires.get(side)


SENSORS: tuple[ExlantixSensorDescription, ...] = (
    ExlantixSensorDescription(
        key="battery_percent",
        translation_key="battery_percent",
        native_unit_of_measurement=PERCENTAGE,
        device_class=SensorDeviceClass.BATTERY,
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda t: t.battery_percent,
    ),
    ExlantixSensorDescription(
        key="battery_kwh",
        translation_key="battery_kwh",
        native_unit_of_measurement=UnitOfEnergy.KILO_WATT_HOUR,
        device_class=SensorDeviceClass.ENERGY_STORAGE,
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda t: t.battery_kwh,
    ),
    ExlantixSensorDescription(
        key="range_km",
        translation_key="range_km",
        native_unit_of_measurement=UnitOfLength.KILOMETERS,
        device_class=SensorDeviceClass.DISTANCE,
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda t: t.range_km,
    ),
    ExlantixSensorDescription(
        key="fuel_range_km",
        translation_key="fuel_range_km",
        native_unit_of_measurement=UnitOfLength.KILOMETERS,
        device_class=SensorDeviceClass.DISTANCE,
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda t: t.fuel_range_km,
    ),
    ExlantixSensorDescription(
        key="total_range_km",
        translation_key="total_range_km",
        native_unit_of_measurement=UnitOfLength.KILOMETERS,
        device_class=SensorDeviceClass.DISTANCE,
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda t: t.total_range_km,
    ),
    ExlantixSensorDescription(
        key="odometer_km",
        translation_key="odometer_km",
        native_unit_of_measurement=UnitOfLength.KILOMETERS,
        device_class=SensorDeviceClass.DISTANCE,
        state_class=SensorStateClass.TOTAL_INCREASING,
        value_fn=lambda t: t.odometer_km,
    ),
    ExlantixSensorDescription(
        key="charging_power_kw",
        translation_key="charging_power_kw",
        native_unit_of_measurement=UnitOfPower.KILO_WATT,
        device_class=SensorDeviceClass.POWER,
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda t: t.charging_power_kw,
    ),
    ExlantixSensorDescription(
        key="charge_remaining_min",
        translation_key="charge_remaining_min",
        native_unit_of_measurement=UnitOfTime.MINUTES,
        device_class=SensorDeviceClass.DURATION,
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda t: t.charge_remaining_min,
    ),
    ExlantixSensorDescription(
        key="inside_temp_c",
        translation_key="inside_temp_c",
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        device_class=SensorDeviceClass.TEMPERATURE,
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda t: t.inside_temp_c,
    ),
    ExlantixSensorDescription(
        key="outside_temp_c",
        translation_key="outside_temp_c",
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        device_class=SensorDeviceClass.TEMPERATURE,
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda t: t.outside_temp_c,
    ),
    ExlantixSensorDescription(
        key="speed_kmh",
        translation_key="speed_kmh",
        native_unit_of_measurement=UnitOfSpeed.KILOMETERS_PER_HOUR,
        device_class=SensorDeviceClass.SPEED,
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda t: t.speed_kmh,
    ),
    ExlantixSensorDescription(
        key="fuel_percent",
        translation_key="fuel_percent",
        native_unit_of_measurement=PERCENTAGE,
        state_class=SensorStateClass.MEASUREMENT,
        icon="mdi:gas-station",
        value_fn=lambda t: t.fuel_percent,
    ),
    ExlantixSensorDescription(
        key="battery_12v",
        translation_key="battery_12v",
        native_unit_of_measurement=UnitOfElectricPotential.VOLT,
        device_class=SensorDeviceClass.VOLTAGE,
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda t: t.battery_12v,
    ),
    ExlantixSensorDescription(
        key="tire_fl",
        translation_key="tire_fl",
        native_unit_of_measurement=UnitOfPressure.BAR,
        device_class=SensorDeviceClass.PRESSURE,
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=_tire("front_left"),
    ),
    ExlantixSensorDescription(
        key="tire_fr",
        translation_key="tire_fr",
        native_unit_of_measurement=UnitOfPressure.BAR,
        device_class=SensorDeviceClass.PRESSURE,
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=_tire("front_right"),
    ),
    ExlantixSensorDescription(
        key="tire_rl",
        translation_key="tire_rl",
        native_unit_of_measurement=UnitOfPressure.BAR,
        device_class=SensorDeviceClass.PRESSURE,
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=_tire("rear_left"),
    ),
    ExlantixSensorDescription(
        key="tire_rr",
        translation_key="tire_rr",
        native_unit_of_measurement=UnitOfPressure.BAR,
        device_class=SensorDeviceClass.PRESSURE,
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=_tire("rear_right"),
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ExlantixConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    coordinator: ExlantixCoordinator = hass.data[DOMAIN][entry.entry_id].coordinator
    async_add_entities(
        ExlantixSensor(coordinator, description) for description in SENSORS
    )


class ExlantixSensor(ExlantixEntity, SensorEntity):
    """Сенсор одного поля телеметрии."""

    entity_description: ExlantixSensorDescription

    def __init__(
        self,
        coordinator: ExlantixCoordinator,
        description: ExlantixSensorDescription,
    ) -> None:
        super().__init__(coordinator, description.key)
        self.entity_description = description

    @property
    def native_value(self) -> float | None:
        return self.entity_description.value_fn(self.coordinator.data)
