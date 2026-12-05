"""Config flow и options flow интеграции EXLANTIX ET."""

from __future__ import annotations

import logging
from typing import Any

import voluptuous as vol
from homeassistant.config_entries import ConfigEntry, ConfigFlow, OptionsFlow
from homeassistant.data_entry_flow import FlowResult
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.selector import (
    TextSelector,
    TextSelectorConfig,
    TextSelectorType,
)

from .const import (
    CONF_ACCESS_TOKEN,
    CONF_ACCOUNT_ID,
    CONF_BATTERY_CAPACITY_KWH,
    CONF_EXPIRES_AT,
    CONF_FUEL_TANK_CAPACITY_L,
    CONF_PASSWORD,
    CONF_PHONE,
    CONF_REFRESH_TOKEN,
    CONF_SCAN_INTERVAL,
    CONF_TELEMATICS_EXPIRES_AT,
    CONF_TELEMATICS_TOKEN,
    CONF_VEHICLE_MODEL,
    CONF_VEHICLE_NAME,
    CONF_VIN,
    DEFAULT_BATTERY_CAPACITY_KWH,
    DEFAULT_FUEL_TANK_CAPACITY_L,
    DEFAULT_SCAN_INTERVAL_MIN,
    DOMAIN,
    MAX_FUEL_TANK_CAPACITY_L,
    MAX_SCAN_INTERVAL_MIN,
    MIN_FUEL_TANK_CAPACITY_L,
    MIN_SCAN_INTERVAL_MIN,
)
from .esteo.api import EsteoApi, vehicle_model, vehicle_name, vehicle_vin
from .esteo.auth import prettify_phone
from .esteo.config import Settings
from .esteo.errors import (
    AuthError,
    ExlantixError,
)
from .esteo.errors import (
    ConnectionError as EsteoConnectionError,
)

_LOGGER = logging.getLogger(__name__)

PASSWORD_SELECTOR = TextSelector(TextSelectorConfig(type=TextSelectorType.PASSWORD))


class _TelematicsUnavailable(Exception):
    """Логин прошёл, но телематический токен Chery получить не удалось."""


USER_SCHEMA = vol.Schema(
    {
        vol.Required(CONF_PHONE): str,
        vol.Required(CONF_PASSWORD): PASSWORD_SELECTOR,
    }
)


def _entry_data(settings: Settings, vehicle: dict[str, Any]) -> dict[str, Any]:
    """Собрать данные config entry из настроек и выбранного автомобиля."""
    return {
        CONF_PHONE: settings.phone,
        CONF_VIN: vehicle_vin(vehicle),
        CONF_VEHICLE_NAME: vehicle_name(vehicle),
        CONF_VEHICLE_MODEL: vehicle_model(vehicle),
        CONF_ACCESS_TOKEN: settings.access_token,
        CONF_REFRESH_TOKEN: settings.refresh_token,
        CONF_EXPIRES_AT: settings.expires_at,
        CONF_ACCOUNT_ID: settings.account_id,
        CONF_TELEMATICS_TOKEN: settings.telematics_token,
        CONF_TELEMATICS_EXPIRES_AT: settings.telematics_expires_at,
    }


class ExlantixConfigFlow(ConfigFlow, domain=DOMAIN):
    """Вход по телефону и паролю, выбор автомобиля."""

    VERSION = 1

    def __init__(self) -> None:
        self._settings: Settings | None = None
        self._vehicles: list[dict[str, Any]] = []
        self._reauth_entry: ConfigEntry | None = None

    # ── первый вход ─────────────────────────────────────────────────────────

    async def async_step_user(self, user_input: dict[str, Any] | None = None) -> FlowResult:
        errors: dict[str, str] = {}

        if user_input is not None:
            try:
                settings, vehicles = await self._async_login(
                    user_input[CONF_PHONE], user_input[CONF_PASSWORD]
                )
            except AuthError:
                errors["base"] = "invalid_auth"
            except _TelematicsUnavailable:
                errors["base"] = "telematics_unavailable"
            except EsteoConnectionError:
                errors["base"] = "cannot_connect"
            except ExlantixError as err:
                _LOGGER.warning("Ошибка входа в ESTEO: %s", err)
                errors["base"] = "unknown"
            except Exception:
                _LOGGER.exception("Неожиданная ошибка входа в ESTEO")
                errors["base"] = "unknown"
            else:
                if not vehicles:
                    errors["base"] = "no_vehicles"
                else:
                    self._settings = settings
                    self._vehicles = vehicles
                    if len(vehicles) == 1:
                        return await self._async_create_entry(vehicles[0])
                    return await self.async_step_vehicle()

        suggested = {CONF_PHONE: user_input.get(CONF_PHONE, "")} if user_input else {}
        return self.async_show_form(
            step_id="user",
            data_schema=self.add_suggested_values_to_schema(USER_SCHEMA, suggested),
            errors=errors,
        )

    async def async_step_vehicle(self, user_input: dict[str, Any] | None = None) -> FlowResult:
        if self._settings is None or not self._vehicles:
            return await self.async_step_user()

        if user_input is not None:
            vin = user_input[CONF_VIN]
            for vehicle in self._vehicles:
                if vehicle_vin(vehicle) == vin:
                    return await self._async_create_entry(vehicle)
            return await self.async_step_vehicle()

        options = {vehicle_vin(vehicle): self._vehicle_label(vehicle) for vehicle in self._vehicles}
        return self.async_show_form(
            step_id="vehicle",
            data_schema=vol.Schema({vol.Required(CONF_VIN): vol.In(options)}),
        )

    async def _async_create_entry(self, vehicle: dict[str, Any]) -> FlowResult:
        assert self._settings is not None
        vin = vehicle_vin(vehicle)
        if not vin:
            return self.async_abort(reason="no_vehicles")

        await self.async_set_unique_id(vin)
        self._async_abort_entries_match({CONF_VIN: vin})

        return self.async_create_entry(
            title=self._vehicle_label(vehicle),
            data=_entry_data(self._settings, vehicle),
            options={
                CONF_SCAN_INTERVAL: DEFAULT_SCAN_INTERVAL_MIN,
                CONF_BATTERY_CAPACITY_KWH: DEFAULT_BATTERY_CAPACITY_KWH,
                CONF_FUEL_TANK_CAPACITY_L: DEFAULT_FUEL_TANK_CAPACITY_L,
            },
        )

    # ── повторная авторизация ───────────────────────────────────────────────

    async def async_step_reauth(self, entry_data: dict[str, Any]) -> FlowResult:
        self._reauth_entry = self.hass.config_entries.async_get_entry(self.context["entry_id"])
        return await self.async_step_reauth_confirm()

    async def async_step_reauth_confirm(
        self, user_input: dict[str, Any] | None = None
    ) -> FlowResult:
        errors: dict[str, str] = {}
        entry = self._reauth_entry
        if entry is None:
            return self.async_abort(reason="reauth_failed")

        if user_input is not None:
            try:
                settings, vehicles = await self._async_login(
                    user_input[CONF_PHONE], user_input[CONF_PASSWORD]
                )
            except AuthError:
                errors["base"] = "invalid_auth"
            except _TelematicsUnavailable:
                errors["base"] = "telematics_unavailable"
            except EsteoConnectionError:
                errors["base"] = "cannot_connect"
            except ExlantixError:
                errors["base"] = "unknown"
            except Exception:
                _LOGGER.exception("Неожиданная ошибка повторного входа")
                errors["base"] = "unknown"
            else:
                vin = entry.data.get(CONF_VIN, "")
                vehicle = next(
                    (item for item in vehicles if vehicle_vin(item) == vin),
                    None,
                )
                data = dict(entry.data)
                data.update(_entry_data(settings, vehicle or {CONF_VIN: vin}))
                # Не подменяем автомобиль, если он пропал из аккаунта.
                data[CONF_VIN] = vin
                self.hass.config_entries.async_update_entry(entry, data=data)
                await self.hass.config_entries.async_reload(entry.entry_id)
                return self.async_abort(reason="reauth_successful")

        phone = entry.data.get(CONF_PHONE, "")
        schema = vol.Schema(
            {
                vol.Required(CONF_PHONE, default=phone): str,
                vol.Required(CONF_PASSWORD): PASSWORD_SELECTOR,
            }
        )
        return self.async_show_form(
            step_id="reauth_confirm",
            data_schema=schema,
            errors=errors,
            description_placeholders={"phone": phone},
        )

    # ── вспомогательное ─────────────────────────────────────────────────────

    async def _async_login(
        self, phone: str, password: str
    ) -> tuple[Settings, list[dict[str, Any]]]:
        """Войти в ESTEO и получить список автомобилей."""
        settings = Settings(phone=prettify_phone(phone))
        api = EsteoApi(settings, async_get_clientsession(self.hass))
        await api.login(phone, password)
        vehicles = await api.get_vehicles()

        # Сразу проверяем телематическую цепочку и сохраняем TSP-токен.
        if vehicles:
            try:
                await api.ensure_telematics_token(force=True)
            except AuthError as err:
                raise _TelematicsUnavailable(str(err)) from err
            except ExlantixError as err:
                _LOGGER.warning("Телематический токен не получен: %s", err)

        return settings, vehicles

    @staticmethod
    def _vehicle_label(vehicle: dict[str, Any]) -> str:
        name = vehicle_name(vehicle)
        model = vehicle_model(vehicle)
        vin = vehicle_vin(vehicle)
        if name and model:
            return f"{name} ({model})"
        if name:
            return name
        if model:
            return f"{model} {vin[-6:]}" if vin else model
        return f"EXLANTIX {vin[-6:]}" if vin else "EXLANTIX ET"

    @staticmethod
    def async_get_options_flow(config_entry: ConfigEntry) -> OptionsFlow:
        return ExlantixOptionsFlow(config_entry)


class ExlantixOptionsFlow(OptionsFlow):
    """Настройки опроса, ёмкости батареи и объёма топливного бака."""

    def __init__(self, config_entry: ConfigEntry) -> None:
        self._config_entry = config_entry

    async def async_step_init(self, user_input: dict[str, Any] | None = None) -> FlowResult:
        if user_input is not None:
            return self.async_create_entry(title="", data=user_input)

        current = {**self._config_entry.data, **self._config_entry.options}
        schema = vol.Schema(
            {
                vol.Required(
                    CONF_SCAN_INTERVAL,
                    default=current.get(CONF_SCAN_INTERVAL, DEFAULT_SCAN_INTERVAL_MIN),
                ): vol.All(
                    vol.Coerce(int),
                    vol.Range(min=MIN_SCAN_INTERVAL_MIN, max=MAX_SCAN_INTERVAL_MIN),
                ),
                vol.Optional(
                    CONF_BATTERY_CAPACITY_KWH,
                    default=current.get(
                        CONF_BATTERY_CAPACITY_KWH,
                        DEFAULT_BATTERY_CAPACITY_KWH,
                    ),
                ): vol.All(vol.Coerce(float), vol.Range(min=0, max=300)),
                vol.Optional(
                    CONF_FUEL_TANK_CAPACITY_L,
                    default=current.get(
                        CONF_FUEL_TANK_CAPACITY_L,
                        DEFAULT_FUEL_TANK_CAPACITY_L,
                    ),
                ): vol.All(
                    vol.Coerce(float),
                    vol.Range(
                        min=MIN_FUEL_TANK_CAPACITY_L,
                        max=MAX_FUEL_TANK_CAPACITY_L,
                    ),
                ),
            }
        )
        return self.async_show_form(step_id="init", data_schema=schema)
