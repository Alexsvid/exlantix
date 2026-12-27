"""Загрузка и проверка конфигурации коллектора.

Токен Home Assistant в конфиг-файле не хранится: он читается только из
переменной окружения, имя которой задано в ``token_env``.
"""

from __future__ import annotations

import json
import os
from collections.abc import Mapping
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from .models import DEFAULT_ENTITY_SUFFIXES, SNAPSHOT_FIELDS


class ConfigError(ValueError):
    """Ошибка конфигурации коллектора."""


#: Ключи, которые нельзя хранить в конфиг-файле.
FORBIDDEN_SECRET_KEYS = frozenset({"token", "ha_token", "access_token", "password"})


@dataclass(frozen=True)
class CollectorConfig:
    """Настройки коллектора. Значения по умолчанию — для Exlantix ET."""

    ha_url: str = "http://homeassistant.local:8123"
    token_env: str = "EXLANTIX_HA_TOKEN"
    db_path: str = "exlantix_collector.sqlite3"
    entity_prefix: str = "exlantix_000001"
    entities: Mapping[str, str] = field(default_factory=dict)
    battery_capacity_kwh: float = 40.0
    fuel_tank_capacity_l: float = 67.0
    step_seconds: int = 300
    merge_gap_seconds: int = 300
    max_interval_seconds: int = 900
    lookback_seconds: int = 3600
    initial_backfill_hours: float = 24.0
    timeout_seconds: float = 30.0

    def __post_init__(self) -> None:
        url = self.ha_url.strip().rstrip("/")
        if not url.startswith(("http://", "https://")):
            raise ConfigError("ha_url должен начинаться с http:// или https://")
        object.__setattr__(self, "ha_url", url)

        if not self.token_env.strip():
            raise ConfigError("token_env не может быть пустым")
        if not self.entity_prefix.strip():
            raise ConfigError("entity_prefix не может быть пустым")
        if not self.db_path.strip():
            raise ConfigError("db_path не может быть пустым")
        if self.step_seconds < 60:
            raise ConfigError("step_seconds должен быть не меньше 60")
        if self.merge_gap_seconds < 0:
            raise ConfigError("merge_gap_seconds не может быть отрицательным")
        if self.max_interval_seconds < self.step_seconds:
            raise ConfigError("max_interval_seconds должен быть не меньше step_seconds")
        if self.lookback_seconds < 0:
            raise ConfigError("lookback_seconds не может быть отрицательным")
        if self.initial_backfill_hours <= 0:
            raise ConfigError("initial_backfill_hours должен быть больше 0")
        if self.timeout_seconds <= 0:
            raise ConfigError("timeout_seconds должен быть больше 0")
        if self.battery_capacity_kwh < 0:
            raise ConfigError("battery_capacity_kwh не может быть отрицательной")
        if self.fuel_tank_capacity_l < 0:
            raise ConfigError("fuel_tank_capacity_l не может быть отрицательной")

        unknown = set(self.entities) - set(SNAPSHOT_FIELDS)
        if unknown:
            raise ConfigError(
                "entities содержит неизвестные поля: " + ", ".join(sorted(unknown))
            )
        for key, value in self.entities.items():
            if not isinstance(value, str) or not value.strip():
                raise ConfigError(f"entities.{key} должен быть непустой строкой")

    def resolved_entities(self) -> dict[str, str]:
        """Вернуть полный словарь field -> entity_id."""
        prefix = self.entity_prefix.strip()
        result = {
            field_name: f"{domain}.{prefix}_{suffix}"
            for field_name, (domain, suffix) in DEFAULT_ENTITY_SUFFIXES.items()
        }
        result.update({key: value.strip() for key, value in self.entities.items()})
        return result

    def resolve_token(self, environ: Mapping[str, str] | None = None) -> str:
        """Прочитать токен из переменной окружения, не логируя значение."""
        env = os.environ if environ is None else environ
        token = env.get(self.token_env, "").strip()
        if not token:
            raise ConfigError(
                f"Не задан токен Home Assistant: установите переменную окружения "
                f"{self.token_env}. В конфиг-файл токен не записывается."
            )
        return token

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> CollectorConfig:
        if not isinstance(data, Mapping):
            raise ConfigError("Конфиг должен быть JSON-объектом")
        forbidden = FORBIDDEN_SECRET_KEYS.intersection(k.lower() for k in data)
        if forbidden:
            raise ConfigError(
                "Секреты нельзя хранить в конфиг-файле: "
                + ", ".join(sorted(forbidden))
                + ". Используйте переменную окружения token_env."
            )
        allowed = {
            "ha_url",
            "token_env",
            "db_path",
            "entity_prefix",
            "entities",
            "battery_capacity_kwh",
            "fuel_tank_capacity_l",
            "step_seconds",
            "merge_gap_seconds",
            "max_interval_seconds",
            "lookback_seconds",
            "initial_backfill_hours",
            "timeout_seconds",
        }
        unknown = set(data) - allowed
        if unknown:
            raise ConfigError("Неизвестные ключи конфига: " + ", ".join(sorted(unknown)))
        kwargs = dict(data)
        if "entities" in kwargs:
            entities = kwargs["entities"]
            if not isinstance(entities, Mapping):
                raise ConfigError("entities должен быть объектом field -> entity_id")
            kwargs["entities"] = dict(entities)
        try:
            return cls(**kwargs)
        except (TypeError, ValueError) as err:
            if isinstance(err, ConfigError):
                raise
            raise ConfigError(f"Некорректный конфиг: {err}") from err

    @classmethod
    def from_file(cls, path: str | os.PathLike[str]) -> CollectorConfig:
        config_path = Path(path)
        try:
            raw = json.loads(config_path.read_text(encoding="utf-8"))
        except OSError as err:
            raise ConfigError(f"Не удалось прочитать конфиг {config_path}: {err}") from err
        except json.JSONDecodeError as err:
            raise ConfigError(f"Некорректный JSON в {config_path}: {err}") from err
        return cls.from_dict(raw)
