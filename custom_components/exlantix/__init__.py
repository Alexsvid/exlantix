"""Интеграция EXLANTIX ET с облаком ESTEO."""

from __future__ import annotations

import logging
from dataclasses import dataclass
from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .const import (
    CONF_ACCESS_TOKEN,
    CONF_ACCOUNT_ID,
    CONF_BATTERY_CAPACITY_KWH,
    CONF_EXPIRES_AT,
    CONF_PHONE,
    CONF_REFRESH_TOKEN,
    CONF_TELEMATICS_EXPIRES_AT,
    CONF_TELEMATICS_TOKEN,
    CONF_VIN,
    DEFAULT_BATTERY_CAPACITY_KWH,
    DOMAIN,
)
from .coordinator import ExlantixCoordinator
from .esteo.api import EsteoApi
from .esteo.config import Settings

_LOGGER = logging.getLogger(__name__)

PLATFORMS: list[Platform] = [
    Platform.SENSOR,
    Platform.BINARY_SENSOR,
    Platform.DEVICE_TRACKER,
]

ExlantixConfigEntry = ConfigEntry


@dataclass
class ExlantixRuntimeData:
    """То, что живёт в ``hass.data`` пока запись загружена."""

    coordinator: ExlantixCoordinator
    options: dict[str, Any]


def _settings_from_entry(entry: ConfigEntry) -> Settings:
    data = {**entry.data, **entry.options}
    return Settings(
        phone=str(data.get(CONF_PHONE, "")),
        vin=str(data.get(CONF_VIN, "")),
        access_token=str(data.get(CONF_ACCESS_TOKEN, "")),
        refresh_token=str(data.get(CONF_REFRESH_TOKEN, "")),
        expires_at=float(data.get(CONF_EXPIRES_AT, 0.0) or 0.0),
        account_id=str(data.get(CONF_ACCOUNT_ID, "")),
        telematics_token=str(data.get(CONF_TELEMATICS_TOKEN, "")),
        telematics_expires_at=float(data.get(CONF_TELEMATICS_EXPIRES_AT, 0.0) or 0.0),
        battery_capacity_kwh=float(
            data.get(CONF_BATTERY_CAPACITY_KWH, DEFAULT_BATTERY_CAPACITY_KWH) or 0.0
        ),
    )


async def async_setup_entry(hass: HomeAssistant, entry: ExlantixConfigEntry) -> bool:
    """Настроить интеграцию для одной учётной записи."""
    settings = _settings_from_entry(entry)
    api = EsteoApi(settings, session=async_get_clientsession(hass))
    coordinator = ExlantixCoordinator(hass, entry, api, settings)

    await coordinator.async_restore_stats()
    await coordinator.async_config_entry_first_refresh()

    hass.data.setdefault(DOMAIN, {})[entry.entry_id] = ExlantixRuntimeData(
        coordinator=coordinator,
        options=dict(entry.options),
    )
    entry.async_on_unload(entry.add_update_listener(_async_entry_updated))
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ExlantixConfigEntry) -> bool:
    """Выгрузить интеграцию."""
    unloaded = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if unloaded:
        hass.data.get(DOMAIN, {}).pop(entry.entry_id, None)
    return unloaded


async def _async_entry_updated(hass: HomeAssistant, entry: ExlantixConfigEntry) -> None:
    """Перезагрузить запись только при изменении настроек (options).

    Токены координатор обновляет через ``async_update_entry``; на них
    перезагружаться не нужно.
    """
    runtime = hass.data.get(DOMAIN, {}).get(entry.entry_id)
    if runtime is not None and runtime.options != dict(entry.options):
        await hass.config_entries.async_reload(entry.entry_id)
