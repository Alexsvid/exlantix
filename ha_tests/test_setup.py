"""Проверка загрузки интеграции и создания сущностей."""

from __future__ import annotations

from unittest.mock import AsyncMock, patch

from homeassistant.helpers import entity_registry as er
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.exlantix.const import (
    CONF_BATTERY_CAPACITY_KWH,
    CONF_FUEL_TANK_CAPACITY_L,
    CONF_PHONE,
    CONF_SCAN_INTERVAL,
    CONF_VIN,
    DOMAIN,
)

VIN = "LRHXXXXXXXX000001"

SAMPLE = {
    "dumpEnergy": "55",
    "chargeState": "1",
    "dynamicPureElectricRange": "72",
    "mileageSurplus": "621",
    "dynamicCombinedRange": "693",
    "odometer": "4455",
    "totalVoltage": "433.2",
    "totalCurrent": "-6.0",
    "remainChargeTime": "479",
    "inCarTemperature": "21",
    "outsideTemp": "-3",
    "vehicleSpeed": "0",
    "oilSurplus": "60",
    "lat": "55.7558",
    "lon": "37.6173",
    "doorLock": "0",
    "frontLeftDoor": "0",
    "backLeftDoor": "1",
    "chargeGunState": "1",
    "onlineStatus": "1",
    "lFrontTyre": "2.4",
    "rFrontTyre": "2.4",
    "lRearTyre": "2.5",
    "rRearTyre": "2.5",
    "engineState": "1",
    "frontHVACState": "1",
    "frontHvacMode": "2",
    "frontHVACSpeed": "4",
    "frontSetTempLeft": "22.5",
    "frontSetTempRight": "21",
    "frontAutoState": "0",
    "backAutoState": "0",
    "ventsMode": "3",
    "hvacDualMode": "1",
    "airQuality": "1",
    "airPurification": "0",
    "dSeatHeatingState": "2",
    "steerWheelHeating": "1",
    "steerWheelHeatLevel": "2",
    "frontWindshieldHeat": "0",
    "fWinHeatingState": "0",
    "rWinHeatingState": "1",
    "sideMirrorHeatSwitch": "2",
    "batteryHeatingSts": "1",
    "batteryPreheatingStatus": "0",
    "rapidHeatSts": "0",
    "rapidColdSts": "1",
    "averageSpeed": "38.5",
    "averageFuel": "7.4",
    "averageFuelUnit": "L/100km",
    "insFuelConsum": "5.2",
    "insFuelConsumUnit": "L/100km",
    "avgHkPowerWhkm": "165.5",
    "lFrontTyreTemp": "24",
    "time": "1767225600000",
}


def _entity_id(hass, unique_id: str) -> str | None:
    registry = er.async_get(hass)
    for entity in registry.entities.values():
        if entity.unique_id == unique_id:
            return entity.entity_id
    return None


async def test_setup_entry_creates_entities(hass) -> None:
    entry = MockConfigEntry(
        domain=DOMAIN,
        unique_id=VIN,
        title="Мой ET (Exlantix ET)",
        data={
            CONF_PHONE: "+79991234567",
            CONF_VIN: VIN,
            "access_token": "access",
            "refresh_token": "refresh",
            "telematics_token": "tsp",
        },
        options={
            CONF_SCAN_INTERVAL: 5,
            CONF_BATTERY_CAPACITY_KWH: 82.0,
            CONF_FUEL_TANK_CAPACITY_L: 60.0,
        },
    )
    entry.add_to_hass(hass)

    api = AsyncMock()
    api.get_realtime = AsyncMock(return_value=SAMPLE)

    with patch("custom_components.exlantix.EsteoApi", return_value=api):
        assert await hass.config_entries.async_setup(entry.entry_id)
        await hass.async_block_till_done()

    assert hass.states.async_entity_ids("sensor")
    assert hass.states.async_entity_ids("binary_sensor")
    assert hass.states.async_entity_ids("device_tracker")

    battery_id = _entity_id(hass, f"{VIN}_battery_percent")
    assert battery_id is not None
    assert hass.states.get(battery_id).state == "55.0"

    kwh_id = _entity_id(hass, f"{VIN}_battery_kwh")
    assert kwh_id is not None
    assert hass.states.get(kwh_id).state == "45.1"

    fuel_range_id = _entity_id(hass, f"{VIN}_fuel_range_km")
    assert fuel_range_id is not None
    assert hass.states.get(fuel_range_id).state == "621.0"

    charging_id = _entity_id(hass, f"{VIN}_charging")
    assert charging_id is not None
    assert hass.states.get(charging_id).state == "on"

    rear_left_id = _entity_id(hass, f"{VIN}_door_rl")
    assert rear_left_id is not None
    assert hass.states.get(rear_left_id).state == "on"

    fuel_volume_id = _entity_id(hass, f"{VIN}_fuel_volume_l")
    assert fuel_volume_id is not None
    assert hass.states.get(fuel_volume_id).state == "36.0"

    distance_id = _entity_id(hass, f"{VIN}_distance_total_km")
    assert distance_id is not None
    assert hass.states.get(distance_id).state == "0.0"

    tracker_id = _entity_id(hass, f"{VIN}_location")
    assert tracker_id is not None
    tracker = hass.states.get(tracker_id)
    assert tracker.attributes["latitude"] == 55.7558
    assert tracker.attributes["longitude"] == 37.6173

    engine_id = _entity_id(hass, f"{VIN}_engine_on")
    assert engine_id is not None
    assert hass.states.get(engine_id).state == "on"

    climate_id = _entity_id(hass, f"{VIN}_climate_on")
    assert climate_id is not None
    assert hass.states.get(climate_id).state == "on"

    climate_mode_id = _entity_id(hass, f"{VIN}_climate_mode")
    assert climate_mode_id is not None
    assert float(hass.states.get(climate_mode_id).state) == 2

    set_temp_id = _entity_id(hass, f"{VIN}_climate_set_temp_left_c")
    assert set_temp_id is not None
    assert float(hass.states.get(set_temp_id).state) == 22.5

    seat_heat_id = _entity_id(hass, f"{VIN}_seat_heat_driver")
    assert seat_heat_id is not None
    assert float(hass.states.get(seat_heat_id).state) == 2

    mirror_id = _entity_id(hass, f"{VIN}_side_mirror_heating")
    assert mirror_id is not None
    assert hass.states.get(mirror_id).state == "on"

    average_fuel_id = _entity_id(hass, f"{VIN}_average_fuel_l_per_100km")
    assert average_fuel_id is not None
    assert float(hass.states.get(average_fuel_id).state) == 7.4

    average_energy_id = _entity_id(hass, f"{VIN}_average_energy_wh_km")
    assert average_energy_id is not None
    assert float(hass.states.get(average_energy_id).state) == 165.5

    tire_temp_id = _entity_id(hass, f"{VIN}_tire_temp_fl")
    assert tire_temp_id is not None
    assert float(hass.states.get(tire_temp_id).state) == 24.0

    api.get_realtime.assert_awaited()
