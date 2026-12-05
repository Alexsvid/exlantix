"""Координатор опроса Chery TSP."""

from __future__ import annotations

import logging
from datetime import timedelta

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ConfigEntryAuthFailed
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .const import (
    CONF_BATTERY_CAPACITY_KWH,
    CONF_SCAN_INTERVAL,
    CONF_VEHICLE_MODEL,
    CONF_VEHICLE_NAME,
    CONF_VIN,
    DEFAULT_BATTERY_CAPACITY_KWH,
    DEFAULT_SCAN_INTERVAL_MIN,
    NAME,
    TOKEN_FIELDS,
)
from .esteo.api import EsteoApi
from .esteo.config import Settings
from .esteo.errors import (
    ApiError,
    AuthError,
)
from .esteo.errors import (
    ConnectionError as EsteoConnectionError,
)
from .esteo.telemetry import Telemetry, from_raw

_LOGGER = logging.getLogger(__name__)


class ExlantixCoordinator(DataUpdateCoordinator[Telemetry]):
    """Опрашивает TSP и нормализует состояние автомобиля."""

    def __init__(
        self,
        hass: HomeAssistant,
        entry: ConfigEntry,
        api: EsteoApi,
        settings: Settings,
    ) -> None:
        self.entry = entry
        self.api = api
        self.settings = settings
        self.vin: str = entry.data[CONF_VIN]
        self.vehicle_name: str | None = entry.data.get(CONF_VEHICLE_NAME) or None
        self.vehicle_model: str | None = entry.data.get(CONF_VEHICLE_MODEL) or None

        options = {**entry.data, **entry.options}
        interval = int(
            options.get(CONF_SCAN_INTERVAL, DEFAULT_SCAN_INTERVAL_MIN)
        )
        self.capacity_kwh = float(
            options.get(
                CONF_BATTERY_CAPACITY_KWH, DEFAULT_BATTERY_CAPACITY_KWH
            )
            or 0.0
        )

        super().__init__(
            hass,
            _LOGGER,
            name=NAME,
            update_interval=timedelta(minutes=max(1, interval)),
        )

    async def _async_update_data(self) -> Telemetry:
        try:
            raw = await self.api.get_realtime(self.vin)
        except AuthError as err:
            raise ConfigEntryAuthFailed(str(err)) from err
        except (ApiError, EsteoConnectionError) as err:
            raise UpdateFailed(str(err)) from err

        telemetry = from_raw(
            self.vin,
            raw,
            source="tsp",
            name=self.vehicle_name,
            model=self.vehicle_model,
            capacity_kwh=self.capacity_kwh,
        )
        self._store_tokens()
        return telemetry

    def _store_tokens(self) -> None:
        """Сохранить обновлённые токены, не вызывая перезагрузку записи."""
        data = dict(self.entry.data)
        changed = False
        for key, attr in TOKEN_FIELDS.items():
            value = getattr(self.settings, attr, None)
            if data.get(key) != value:
                data[key] = value
                changed = True
        if changed:
            self.hass.config_entries.async_update_entry(self.entry, data=data)
