"""Проверка накопительных счётчиков в HA и их сохранения."""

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

FIRST = {
    "dumpEnergy": "55",
    "chargeState": "1",
    "dynamicPureElectricRange": "72",
    "mileageSurplus": "621",
    "dynamicCombinedRange": "693",
    "odometer": "4455",
    "oilSurplus": "60",
    "chargeGunState": "1",
    "onlineStatus": "1",
}

SECOND = {
    **FIRST,
    "dumpEnergy": "45",
    "chargeState": "0",
    "odometer": "4555",
    "oilSurplus": "50",
    "chargeGunState": "0",
}


def _entity_id(hass, unique_id: str) -> str | None:
    registry = er.async_get(hass)
    for entity in registry.entities.values():
        if entity.unique_id == unique_id:
            return entity.entity_id
    return None


async def test_counters_update_and_survive_reload(hass) -> None:
    entry = MockConfigEntry(
        domain=DOMAIN,
        unique_id=VIN,
        title="Тестовый ET",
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
    api.get_realtime = AsyncMock(return_value=FIRST)

    with patch("custom_components.exlantix.EsteoApi", return_value=api):
        assert await hass.config_entries.async_setup(entry.entry_id)
        await hass.async_block_till_done()

        api.get_realtime = AsyncMock(return_value=SECOND)
        coordinator = hass.data[DOMAIN][entry.entry_id].coordinator
        await coordinator.async_refresh()
        await hass.async_block_till_done()

        distance_id = _entity_id(hass, f"{VIN}_distance_total_km")
        fuel_id = _entity_id(hass, f"{VIN}_fuel_used_total_l")
        energy_id = _entity_id(hass, f"{VIN}_energy_used_total_kwh")
        fuel_cons_id = _entity_id(hass, f"{VIN}_fuel_l_per_100km")
        energy_cons_id = _entity_id(hass, f"{VIN}_energy_kwh_per_100km")
        assert distance_id and fuel_id and energy_id
        assert fuel_cons_id and energy_cons_id

        assert hass.states.get(distance_id).state == "100.0"
        assert hass.states.get(fuel_id).state == "6.0"
        assert hass.states.get(energy_id).state == "8.2"
        assert hass.states.get(fuel_cons_id).state == "6.0"
        assert hass.states.get(energy_cons_id).state == "8.2"

        # Перезагрузка не должна учесть те же 100 км ещё раз.
        await hass.config_entries.async_reload(entry.entry_id)
        await hass.async_block_till_done()

        assert hass.states.get(distance_id).state == "100.0"
        assert hass.states.get(fuel_id).state == "6.0"
        assert hass.states.get(energy_id).state == "8.2"
