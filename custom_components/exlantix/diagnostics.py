"""Диагностика интеграции EXLANTIX ET.

Полезно при разборе проблем: отдаёт состояние автомобиля и параметры
записи, вырезая токены, телефон и прочие секреты.
"""

from __future__ import annotations

from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant

from .const import DOMAIN, TOKEN_FIELDS

_SECRET_KEYS = set(TOKEN_FIELDS) | {"phone"}


def _redact(data: dict[str, Any]) -> dict[str, Any]:
    result = dict(data)
    for key in _SECRET_KEYS:
        value = result.get(key)
        if isinstance(value, str) and value:
            result[key] = f"…{value[-4:]}" if len(value) > 4 else "…"
    return result


async def async_get_config_entry_diagnostics(
    hass: HomeAssistant, entry: ConfigEntry
) -> dict[str, Any]:
    """Вернуть диагностику записи для скачивания из UI."""
    runtime = hass.data.get(DOMAIN, {}).get(entry.entry_id)
    telemetry = runtime.coordinator.data if runtime else None
    consumption = None
    if runtime is not None:
        consumption = runtime.coordinator.stats.to_dict()
        consumption["battery_capacity_kwh"] = runtime.coordinator.capacity_kwh
        consumption["fuel_tank_capacity_l"] = runtime.coordinator.fuel_tank_capacity_l
    return {
        "entry": {
            "data": _redact(dict(entry.data)),
            "options": dict(entry.options),
        },
        "telemetry": telemetry.to_dict() if telemetry is not None else None,
        "consumption": consumption,
    }
