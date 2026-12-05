"""Константы интеграции EXLANTIX ET (ESTEO)."""

from __future__ import annotations

DOMAIN = "exlantix"
NAME = "EXLANTIX ET"
VERSION = "0.1.0"
ISSUE_URL = "https://github.com/alexsviridov/Exlantix/issues"

# ── Конфигурация ─────────────────────────────────────────────────────────────
CONF_PHONE = "phone"
CONF_PASSWORD = "password"
CONF_VIN = "vin"
CONF_VEHICLE_NAME = "vehicle_name"
CONF_VEHICLE_MODEL = "vehicle_model"
CONF_VEHICLES = "vehicles"

CONF_ACCESS_TOKEN = "access_token"
CONF_REFRESH_TOKEN = "refresh_token"
CONF_EXPIRES_AT = "expires_at"
CONF_ACCOUNT_ID = "account_id"
CONF_TELEMATICS_TOKEN = "telematics_token"
CONF_TELEMATICS_EXPIRES_AT = "telematics_expires_at"

CONF_SCAN_INTERVAL = "scan_interval"
CONF_BATTERY_CAPACITY_KWH = "battery_capacity_kwh"

DEFAULT_SCAN_INTERVAL_MIN = 5
MIN_SCAN_INTERVAL_MIN = 1
MAX_SCAN_INTERVAL_MIN = 1440
DEFAULT_BATTERY_CAPACITY_KWH = 0.0

#: Поля, которые обновляются в config entry после refresh токенов.
TOKEN_FIELDS = {
    CONF_ACCESS_TOKEN: "access_token",
    CONF_REFRESH_TOKEN: "refresh_token",
    CONF_EXPIRES_AT: "expires_at",
    CONF_ACCOUNT_ID: "account_id",
    CONF_TELEMATICS_TOKEN: "telematics_token",
    CONF_TELEMATICS_EXPIRES_AT: "telematics_expires_at",
}
