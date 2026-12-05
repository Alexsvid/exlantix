"""Тесты config flow и options flow EXLANTIX ET."""

from __future__ import annotations

from unittest.mock import AsyncMock, patch

from homeassistant import config_entries
from homeassistant.data_entry_flow import FlowResultType
from homeassistant.loader import async_get_integration

from custom_components.exlantix.const import (
    CONF_BATTERY_CAPACITY_KWH,
    CONF_FUEL_TANK_CAPACITY_L,
    CONF_PHONE,
    CONF_SCAN_INTERVAL,
    CONF_VIN,
    DOMAIN,
)
from custom_components.exlantix.esteo.errors import AuthError

VEHICLES = [
    {
        "vin": "LRHXXXXXXXX000001",
        "nickname": "Мой ET",
        "modelName": "Exlantix ET",
    },
    {
        "vin": "LRHXXXXXXXX000002",
        "nickname": "Второй",
        "modelName": "Exlantix ET",
    },
]


def _api(vehicles=None, login_error=None):
    api = AsyncMock()
    api.login = AsyncMock(side_effect=login_error)
    api.get_vehicles = AsyncMock(return_value=vehicles or VEHICLES)
    api.ensure_telematics_token = AsyncMock(return_value="tsp-token")
    return api


async def test_integration_manifest_loads(hass) -> None:
    integration = await async_get_integration(hass, DOMAIN)
    assert integration.name == "EXLANTIX ET (ESTEO)"
    assert integration.version is not None


async def test_user_flow_single_vehicle(hass) -> None:
    with patch(
        "custom_components.exlantix.config_flow.EsteoApi",
        return_value=_api(VEHICLES[:1]),
    ):
        result = await hass.config_entries.flow.async_init(
            DOMAIN, context={"source": config_entries.SOURCE_USER}
        )
        assert result["type"] is FlowResultType.FORM
        assert result["step_id"] == "user"

        result = await hass.config_entries.flow.async_configure(
            result["flow_id"],
            {CONF_PHONE: "+79991234567", "password": "secret"},
        )

    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert result["data"][CONF_VIN] == VEHICLES[0]["vin"]
    assert result["options"][CONF_SCAN_INTERVAL] == 5
    assert result["options"][CONF_FUEL_TANK_CAPACITY_L] == 0.0


async def test_user_flow_multiple_vehicles(hass) -> None:
    with patch(
        "custom_components.exlantix.config_flow.EsteoApi",
        return_value=_api(),
    ):
        result = await hass.config_entries.flow.async_init(
            DOMAIN, context={"source": config_entries.SOURCE_USER}
        )
        result = await hass.config_entries.flow.async_configure(
            result["flow_id"],
            {CONF_PHONE: "+79991234567", "password": "secret"},
        )
        assert result["type"] is FlowResultType.FORM
        assert result["step_id"] == "vehicle"

        result = await hass.config_entries.flow.async_configure(
            result["flow_id"], {CONF_VIN: VEHICLES[1]["vin"]}
        )

    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert result["data"][CONF_VIN] == VEHICLES[1]["vin"]


async def test_user_flow_invalid_auth(hass) -> None:
    with patch(
        "custom_components.exlantix.config_flow.EsteoApi",
        return_value=_api(login_error=AuthError("bad")),
    ):
        result = await hass.config_entries.flow.async_init(
            DOMAIN, context={"source": config_entries.SOURCE_USER}
        )
        result = await hass.config_entries.flow.async_configure(
            result["flow_id"],
            {CONF_PHONE: "+79991234567", "password": "wrong"},
        )

    assert result["type"] is FlowResultType.FORM
    assert result["errors"] == {"base": "invalid_auth"}


async def test_options_flow_updates_settings(hass) -> None:
    from pytest_homeassistant_custom_component.common import MockConfigEntry

    entry = MockConfigEntry(
        domain=DOMAIN,
        unique_id=VEHICLES[0]["vin"],
        data={
            CONF_PHONE: "+79991234567",
            CONF_VIN: VEHICLES[0]["vin"],
            "access_token": "access",
            "refresh_token": "refresh",
        },
        options={
            CONF_SCAN_INTERVAL: 5,
            CONF_BATTERY_CAPACITY_KWH: 0.0,
            CONF_FUEL_TANK_CAPACITY_L: 0.0,
        },
    )
    entry.add_to_hass(hass)

    result = await hass.config_entries.options.async_init(entry.entry_id)
    assert result["type"] is FlowResultType.FORM
    assert result["step_id"] == "init"

    result = await hass.config_entries.options.async_configure(
        result["flow_id"],
        {
            CONF_SCAN_INTERVAL: 15,
            CONF_BATTERY_CAPACITY_KWH: 82.0,
            CONF_FUEL_TANK_CAPACITY_L: 60.0,
        },
    )

    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert entry.options[CONF_SCAN_INTERVAL] == 15
    assert entry.options[CONF_BATTERY_CAPACITY_KWH] == 82.0
    assert entry.options[CONF_FUEL_TANK_CAPACITY_L] == 60.0
