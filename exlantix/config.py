"""Конфигурация standalone-приложения (облако ESTEO)."""

from __future__ import annotations

import json
import os
import time
from dataclasses import asdict, dataclass, fields
from pathlib import Path
from typing import Any

from .constants import (
    DEFAULT_AUDIENCE,
    DEFAULT_BASE_URL,
    DEFAULT_BRAND,
    DEFAULT_CHANNEL_ID,
    DEFAULT_CLIENT_ID,
    DEFAULT_IDP_URL,
    DEFAULT_REDIRECT_URI,
    DEFAULT_SCOPE,
    TSP_APP_ID,
    TSP_APP_SECRET,
    TSP_TAG_ENCRYPT,
    TSP_URL,
)

CONFIG_ENV = "EXLANTIX_CONFIG"
DEFAULT_CONFIG_PATH = (
    Path(os.environ.get("XDG_CONFIG_HOME", Path.home() / ".config"))
    / "exlantix"
    / "config.json"
)

SECRET_FIELDS = {
    "access_token",
    "refresh_token",
    "telematics_token",
    "tsp_app_secret",
    "mqtt_password",
    "mqtt_username",
}


@dataclass
class Settings:
    """Настройки аккаунта, автомобиля и вывода."""

    # ESTEO / OAuth
    base_url: str = DEFAULT_BASE_URL
    idp_url: str = DEFAULT_IDP_URL
    client_id: str = DEFAULT_CLIENT_ID
    audience: str = DEFAULT_AUDIENCE
    redirect_uri: str = DEFAULT_REDIRECT_URI
    scope: str = DEFAULT_SCOPE
    brand: str = DEFAULT_BRAND
    channel_id: int = DEFAULT_CHANNEL_ID

    # Сессия
    access_token: str = ""
    refresh_token: str = ""
    expires_at: float = 0.0
    phone: str = ""
    vin: str = ""

    #: Телематический аккаунт Chery (``tUserId`` и токен TSP).
    account_id: str = ""
    telematics_token: str = ""
    telematics_expires_at: float = 0.0

    #: Прямой доступ к Chery TSP (real-time).
    tenant_id: str = ""
    tsp_base_url: str = TSP_URL
    tsp_app_id: str = TSP_APP_ID
    tsp_app_secret: str = TSP_APP_SECRET
    tsp_tag_encrypt: str = TSP_TAG_ENCRYPT

    #: Ёмкость тяговой батареи, кВт·ч. Нужна только для пересчёта процента
    #: заряда в остаток энергии; сам SOC TSP отдаёт в ``dumpEnergy``.
    battery_capacity_kwh: float = 0.0

    # Опрос и вывод
    scan_interval: int = 60
    mqtt_host: str = ""
    mqtt_port: int = 1883
    mqtt_username: str = ""
    mqtt_password: str = ""
    mqtt_base_topic: str = "exlantix"
    mqtt_discovery: bool = False

    # ── загрузка/сохранение ──────────────────────────────────────────────────

    @classmethod
    def path(cls) -> Path:
        return Path(os.environ.get(CONFIG_ENV, DEFAULT_CONFIG_PATH)).expanduser()

    @classmethod
    def load(cls, path: Path | None = None) -> "Settings":
        config_path = path or cls.path()
        data: dict[str, Any] = {}
        if config_path.exists():
            try:
                data = json.loads(config_path.read_text(encoding="utf-8"))
            except (OSError, json.JSONDecodeError) as exc:
                raise RuntimeError(
                    f"Не удалось прочитать {config_path}: {exc}"
                ) from exc
        known = {field.name for field in fields(cls)}
        settings = cls(**{k: v for k, v in data.items() if k in known})
        settings.apply_env()
        return settings

    def save(self, path: Path | None = None) -> Path:
        config_path = path or self.path()
        config_path.parent.mkdir(parents=True, exist_ok=True)
        tmp = config_path.with_suffix(".tmp")
        tmp.write_text(
            json.dumps(asdict(self), ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        os.chmod(tmp, 0o600)
        tmp.replace(config_path)
        os.chmod(config_path, 0o600)
        return config_path

    def apply_env(self) -> None:
        """Переопределение через переменные окружения (удобно для cron/CI)."""
        mapping = {
            "EXLANTIX_BASE_URL": "base_url",
            "EXLANTIX_IDP_URL": "idp_url",
            "EXLANTIX_CLIENT_ID": "client_id",
            "EXLANTIX_AUDIENCE": "audience",
            "EXLANTIX_REDIRECT_URI": "redirect_uri",
            "EXLANTIX_SCOPE": "scope",
            "EXLANTIX_BRAND": "brand",
            "EXLANTIX_CHANNEL_ID": "channel_id",
            "EXLANTIX_ACCESS_TOKEN": "access_token",
            "EXLANTIX_REFRESH_TOKEN": "refresh_token",
            "EXLANTIX_EXPIRES_AT": "expires_at",
            "EXLANTIX_PHONE": "phone",
            "EXLANTIX_VIN": "vin",
            "EXLANTIX_ACCOUNT_ID": "account_id",
            "EXLANTIX_TELEMATICS_TOKEN": "telematics_token",
            "EXLANTIX_TELEMATICS_EXPIRES_AT": "telematics_expires_at",
            "EXLANTIX_TENANT_ID": "tenant_id",
            "EXLANTIX_TSP_BASE_URL": "tsp_base_url",
            "EXLANTIX_TSP_APP_ID": "tsp_app_id",
            "EXLANTIX_TSP_APP_SECRET": "tsp_app_secret",
            "EXLANTIX_TSP_TAG_ENCRYPT": "tsp_tag_encrypt",
            "EXLANTIX_BATTERY_CAPACITY_KWH": "battery_capacity_kwh",
            "EXLANTIX_SCAN_INTERVAL": "scan_interval",
            "EXLANTIX_MQTT_HOST": "mqtt_host",
            "EXLANTIX_MQTT_PORT": "mqtt_port",
            "EXLANTIX_MQTT_USERNAME": "mqtt_username",
            "EXLANTIX_MQTT_PASSWORD": "mqtt_password",
            "EXLANTIX_MQTT_BASE_TOPIC": "mqtt_base_topic",
            "EXLANTIX_MQTT_DISCOVERY": "mqtt_discovery",
        }
        int_fields = {"channel_id", "scan_interval", "mqtt_port"}
        float_fields = {"expires_at", "telematics_expires_at", "battery_capacity_kwh"}
        for env_name, attr in mapping.items():
            value = os.environ.get(env_name)
            if value is None or value == "":
                continue
            try:
                if attr in int_fields:
                    setattr(self, attr, int(value))
                elif attr in float_fields:
                    setattr(self, attr, float(value))
                elif attr == "mqtt_discovery":
                    setattr(self, attr, value.lower() in {"1", "true", "yes", "on"})
                else:
                    setattr(self, attr, value)
            except ValueError:
                continue

    def redacted(self) -> dict[str, Any]:
        data = asdict(self)
        for key in SECRET_FIELDS:
            value = data.get(key)
            if isinstance(value, str) and value:
                data[key] = value[:8] + "…" + value[-4:]
        return data

    def update(self, values: dict[str, Any]) -> None:
        known = {field.name for field in fields(self)}
        for key, value in values.items():
            if key in known and value is not None:
                setattr(self, key, value)

    # ── токены ───────────────────────────────────────────────────────────────

    def token_expired(self, skew_seconds: int = 60) -> bool:
        if not self.expires_at:
            return False
        return self.expires_at - skew_seconds <= time.time()

    def telematics_expired(self, skew_seconds: int = 30 * 86400) -> bool:
        """TSP-токен обновляется заранее — как в приложении (за месяц)."""
        if not self.telematics_token:
            return True
        if not self.telematics_expires_at:
            return False
        return self.telematics_expires_at - skew_seconds <= time.time()
