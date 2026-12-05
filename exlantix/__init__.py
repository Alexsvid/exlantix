"""EXLANTIX ET — standalone-клиент облака ESTEO.

Тяжёлые модули (aiohttp) импортируются лениво, чтобы ``exlantix.telemetry``
можно было тестировать без сетевых зависимостей.
"""

from __future__ import annotations

from typing import Any

from .constants import VERSION

__all__ = [
    "EsteoApi",
    "ExlantixApi",
    "ExlantixError",
    "Settings",
    "Telemetry",
    "TspClient",
    "VERSION",
    "from_raw",
]


def __getattr__(name: str) -> Any:
    if name in {"EsteoApi", "ExlantixApi", "ExlantixError"}:
        from . import api, errors

        return {
            "EsteoApi": api.EsteoApi,
            "ExlantixApi": api.EsteoApi,
            "ExlantixError": errors.ExlantixError,
        }[name]
    if name == "Settings":
        from .config import Settings

        return Settings
    if name in {"Telemetry", "from_raw"}:
        from . import telemetry

        return getattr(telemetry, name)
    if name == "TspClient":
        from .tsp import TspClient

        return TspClient
    raise AttributeError(name)
