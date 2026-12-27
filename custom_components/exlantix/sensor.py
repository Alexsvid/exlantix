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
    UnitOfEnergyDistance,
    UnitOfLength,
    UnitOfPower,
    UnitOfPressure,
    UnitOfSpeed,
    UnitOfTemperature,
    UnitOfTime,
    UnitOfVolume,
)
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from . import ExlantixConfigEntry
from .const import DOMAIN, ENERGY_CONSUMPTION_UNIT, FUEL_CONSUMPTION_UNIT
from .coordinator import ExlantixCoordinator
from .entity import ExlantixEntity
from .esteo.stats import ConsumptionTracker
from .esteo.telemetry import Telemetry


@dataclass(frozen=True, kw_only=True)
class ExlantixSensorDescription(SensorEntityDescription):
    """Описание сенсора: мгновенное значение или накопительная статистика."""

    value_fn: Callable[[Telemetry], float | None] | None = None
    stats_fn: Callable[[ConsumptionTracker], float | None] | None = None


def _tire(side: str) -> Callable[[Telemetry], float | None]:
    return lambda telemetry: telemetry.tires.get(side)


def _tire_temp(side: str) -> Callable[[Telemetry], float | None]:
    return lambda telemetry: telemetry.tire_temps_c.get(side)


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
        key="distance_total_km",
        translation_key="distance_total_km",
        native_unit_of_measurement=UnitOfLength.KILOMETERS,
        device_class=SensorDeviceClass.DISTANCE,
        state_class=SensorStateClass.TOTAL_INCREASING,
        suggested_display_precision=1,
        icon="mdi:road-variant",
        stats_fn=lambda s: s.distance_km,
    ),
    ExlantixSensorDescription(
        key="fuel_used_total_l",
        translation_key="fuel_used_total_l",
        native_unit_of_measurement=UnitOfVolume.LITERS,
        device_class=SensorDeviceClass.VOLUME,
        state_class=SensorStateClass.TOTAL_INCREASING,
        suggested_display_precision=2,
        icon="mdi:gas-station",
        stats_fn=lambda s: s.fuel_used_l if s.fuel_tank_capacity_l > 0 else None,
    ),
    ExlantixSensorDescription(
        key="energy_used_total_kwh",
        translation_key="energy_used_total_kwh",
        native_unit_of_measurement=UnitOfEnergy.KILO_WATT_HOUR,
        device_class=SensorDeviceClass.ENERGY,
        state_class=SensorStateClass.TOTAL_INCREASING,
        suggested_display_precision=2,
        icon="mdi:battery-arrow-down",
        stats_fn=(lambda s: s.energy_used_kwh if s.battery_capacity_kwh > 0 else None),
    ),
    ExlantixSensorDescription(
        key="energy_charged_total_kwh",
        translation_key="energy_charged_total_kwh",
        native_unit_of_measurement=UnitOfEnergy.KILO_WATT_HOUR,
        device_class=SensorDeviceClass.ENERGY,
        state_class=SensorStateClass.TOTAL_INCREASING,
        suggested_display_precision=2,
        icon="mdi:battery-charging",
        stats_fn=(lambda s: s.energy_charged_kwh if s.battery_capacity_kwh > 0 else None),
    ),
    ExlantixSensorDescription(
        key="fuel_l_per_100km",
        translation_key="fuel_l_per_100km",
        native_unit_of_measurement=FUEL_CONSUMPTION_UNIT,
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=1,
        icon="mdi:fuel",
        stats_fn=lambda s: s.fuel_l_per_100km,
    ),
    ExlantixSensorDescription(
        key="energy_kwh_per_100km",
        translation_key="energy_kwh_per_100km",
        native_unit_of_measurement=ENERGY_CONSUMPTION_UNIT,
        device_class=SensorDeviceClass.ENERGY_DISTANCE,
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=1,
        icon="mdi:lightning-bolt",
        stats_fn=lambda s: s.energy_kwh_per_100km,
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
        key="fuel_volume_l",
        translation_key="fuel_volume_l",
        native_unit_of_measurement=UnitOfVolume.LITERS,
        device_class=SensorDeviceClass.VOLUME_STORAGE,
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=1,
        icon="mdi:fuel",
        stats_fn=lambda s: s.fuel_volume_l,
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
    # Климат и двигатель
    ExlantixSensorDescription(
        key="climate_mode",
        translation_key="climate_mode",
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=0,
        icon="mdi:air-conditioner",
        value_fn=lambda t: t.climate_mode,
    ),
    ExlantixSensorDescription(
        key="climate_fan_speed",
        translation_key="climate_fan_speed",
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=0,
        icon="mdi:fan",
        value_fn=lambda t: t.climate_fan_speed,
    ),
    ExlantixSensorDescription(
        key="climate_set_temp_left_c",
        translation_key="climate_set_temp_left_c",
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        device_class=SensorDeviceClass.TEMPERATURE,
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda t: t.climate_set_temp_left_c,
    ),
    ExlantixSensorDescription(
        key="climate_set_temp_right_c",
        translation_key="climate_set_temp_right_c",
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        device_class=SensorDeviceClass.TEMPERATURE,
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda t: t.climate_set_temp_right_c,
    ),
    ExlantixSensorDescription(
        key="climate_airflow_mode",
        translation_key="climate_airflow_mode",
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=0,
        icon="mdi:air-vent",
        value_fn=lambda t: t.climate_airflow_mode,
    ),
    ExlantixSensorDescription(
        key="air_quality",
        translation_key="air_quality",
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=0,
        icon="mdi:air-purifier",
        value_fn=lambda t: t.air_quality,
    ),
    # Обогрев и вентиляция
    ExlantixSensorDescription(
        key="seat_heat_driver",
        translation_key="seat_heat_driver",
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=0,
        icon="mdi:car-seat-heater",
        value_fn=lambda t: t.seat_heat_driver,
    ),
    ExlantixSensorDescription(
        key="seat_heat_passenger",
        translation_key="seat_heat_passenger",
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=0,
        icon="mdi:car-seat-heater",
        value_fn=lambda t: t.seat_heat_passenger,
    ),
    ExlantixSensorDescription(
        key="seat_heat_rear_left",
        translation_key="seat_heat_rear_left",
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=0,
        icon="mdi:car-seat-heater",
        value_fn=lambda t: t.seat_heat_rear_left,
    ),
    ExlantixSensorDescription(
        key="seat_heat_rear_middle",
        translation_key="seat_heat_rear_middle",
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=0,
        icon="mdi:car-seat-heater",
        value_fn=lambda t: t.seat_heat_rear_middle,
    ),
    ExlantixSensorDescription(
        key="seat_heat_rear_right",
        translation_key="seat_heat_rear_right",
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=0,
        icon="mdi:car-seat-heater",
        value_fn=lambda t: t.seat_heat_rear_right,
    ),
    ExlantixSensorDescription(
        key="seat_vent_driver",
        translation_key="seat_vent_driver",
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=0,
        icon="mdi:car-seat-cooler",
        value_fn=lambda t: t.seat_vent_driver,
    ),
    ExlantixSensorDescription(
        key="seat_vent_passenger",
        translation_key="seat_vent_passenger",
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=0,
        icon="mdi:car-seat-cooler",
        value_fn=lambda t: t.seat_vent_passenger,
    ),
    ExlantixSensorDescription(
        key="seat_vent_rear_left",
        translation_key="seat_vent_rear_left",
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=0,
        icon="mdi:car-seat-cooler",
        value_fn=lambda t: t.seat_vent_rear_left,
    ),
    ExlantixSensorDescription(
        key="seat_vent_rear_middle",
        translation_key="seat_vent_rear_middle",
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=0,
        icon="mdi:car-seat-cooler",
        value_fn=lambda t: t.seat_vent_rear_middle,
    ),
    ExlantixSensorDescription(
        key="seat_vent_rear_right",
        translation_key="seat_vent_rear_right",
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=0,
        icon="mdi:car-seat-cooler",
        value_fn=lambda t: t.seat_vent_rear_right,
    ),
    ExlantixSensorDescription(
        key="steering_wheel_heat_level",
        translation_key="steering_wheel_heat_level",
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=0,
        icon="mdi:steering",
        value_fn=lambda t: t.steering_wheel_heat_level,
    ),
    ExlantixSensorDescription(
        key="side_mirror_heating_level",
        translation_key="side_mirror_heating_level",
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=0,
        icon="mdi:car-side",
        value_fn=lambda t: t.side_mirror_heating_level,
    ),
    ExlantixSensorDescription(
        key="battery_heating_status",
        translation_key="battery_heating_status",
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=0,
        icon="mdi:thermometer",
        value_fn=lambda t: t.battery_heating_status,
    ),
    ExlantixSensorDescription(
        key="battery_preheating_status",
        translation_key="battery_preheating_status",
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=0,
        icon="mdi:thermometer",
        value_fn=lambda t: t.battery_preheating_status,
    ),
    ExlantixSensorDescription(
        key="rapid_heating_status",
        translation_key="rapid_heating_status",
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=0,
        icon="mdi:fire",
        value_fn=lambda t: t.rapid_heating_status,
    ),
    ExlantixSensorDescription(
        key="rapid_cooling_status",
        translation_key="rapid_cooling_status",
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=0,
        icon="mdi:snowflake",
        value_fn=lambda t: t.rapid_cooling_status,
    ),
    # Бортовой компьютер
    ExlantixSensorDescription(
        key="average_speed_kmh",
        translation_key="average_speed_kmh",
        native_unit_of_measurement=UnitOfSpeed.KILOMETERS_PER_HOUR,
        device_class=SensorDeviceClass.SPEED,
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda t: t.average_speed_kmh,
    ),
    ExlantixSensorDescription(
        key="average_fuel_l_per_100km",
        translation_key="average_fuel_l_per_100km",
        native_unit_of_measurement=FUEL_CONSUMPTION_UNIT,
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=1,
        icon="mdi:fuel",
        value_fn=lambda t: t.average_fuel_l_per_100km,
    ),
    ExlantixSensorDescription(
        key="instant_fuel_consumption_l_per_100km",
        translation_key="instant_fuel_consumption_l_per_100km",
        native_unit_of_measurement=FUEL_CONSUMPTION_UNIT,
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=1,
        icon="mdi:fuel",
        value_fn=lambda t: t.instant_fuel_l_per_100km,
    ),
    ExlantixSensorDescription(
        key="average_energy_wh_km",
        translation_key="average_energy_wh_km",
        native_unit_of_measurement=UnitOfEnergyDistance.WATT_HOUR_PER_KM,
        device_class=SensorDeviceClass.ENERGY_DISTANCE,
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=1,
        icon="mdi:lightning-bolt",
        value_fn=lambda t: t.average_energy_wh_km,
    ),
    # Температура шин
    ExlantixSensorDescription(
        key="tire_temp_fl",
        translation_key="tire_temp_fl",
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        device_class=SensorDeviceClass.TEMPERATURE,
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=_tire_temp("front_left"),
    ),
    ExlantixSensorDescription(
        key="tire_temp_fr",
        translation_key="tire_temp_fr",
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        device_class=SensorDeviceClass.TEMPERATURE,
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=_tire_temp("front_right"),
    ),
    ExlantixSensorDescription(
        key="tire_temp_rl",
        translation_key="tire_temp_rl",
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        device_class=SensorDeviceClass.TEMPERATURE,
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=_tire_temp("rear_left"),
    ),
    ExlantixSensorDescription(
        key="tire_temp_rr",
        translation_key="tire_temp_rr",
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        device_class=SensorDeviceClass.TEMPERATURE,
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=_tire_temp("rear_right"),
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ExlantixConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    coordinator: ExlantixCoordinator = hass.data[DOMAIN][entry.entry_id].coordinator
    async_add_entities(ExlantixSensor(coordinator, description) for description in SENSORS)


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
        description = self.entity_description
        if description.stats_fn is not None:
            return description.stats_fn(self.coordinator.stats)
        if description.value_fn is not None:
            return description.value_fn(self.coordinator.data)
        return None
