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

    api.get_realtime.assert_awaited()
