"""Мелкие утилиты для разбора JSON облака."""

from __future__ import annotations

import math
from typing import Any


def deep_get(data: Any, *keys: str, default: Any = None) -> Any:
    """Достать верхнеуровневое значение по списку альтернативных ключей."""
    if not isinstance(data, dict):
        return default
    lowered = {str(k).lower(): v for k, v in data.items()}
    for key in keys:
        if key in data and data[key] is not None:
            return data[key]
        value = lowered.get(key.lower())
        if value is not None:
            return value
    return default


def find_value(data: Any, *aliases: str, default: Any = None) -> Any:
    """Найти значение по любому из ключей, включая вложенные dict.

    Поля в разных прошивках называются по-разному (``soc`` /
    ``batterySoc`` / ``evBatterySoc``), поэтому ищем регистронезависимо
    на глубину до трёх уровней.
    """
    wanted = [alias.lower() for alias in aliases]

    def walk(node: Any, depth: int) -> Any:
        if depth > 3 or not isinstance(node, dict):
            return None
        lowered = {str(key).lower(): value for key, value in node.items()}
        # Порядок псевдонимов важен: ``soc`` должен побеждать ``dumpEnergy``.
        for alias in wanted:
            value = lowered.get(alias)
            if value is not None and not isinstance(value, (dict, list)):
                return value
        for value in node.values():
            if isinstance(value, dict):
                found = walk(value, depth + 1)
                if found is not None:
                    return found
        return None

    value = walk(data, 0)
    return default if value is None else value


def unwrap(payload: Any) -> Any:
    """Развернуть типовые конверты ``{code, data}`` / ``{result: ...}``."""
    current = payload
    for _ in range(4):
        if not isinstance(current, dict):
            return current
        for key in ("data", "result", "payload", "body"):
            nxt = current.get(key)
            if isinstance(nxt, (dict, list)) and nxt:
                current = nxt
                break
        else:
            return current
    return current


def as_float(value: Any) -> float | None:
    if value is None or isinstance(value, bool):
        return None
    try:
        number = float(value)
    except (TypeError, ValueError):
        return None
    if math.isnan(number) or math.isinf(number):
        return None
    return number


def as_bool(value: Any) -> bool | None:
    if value is None:
        return None
    if isinstance(value, bool):
        return value
    if isinstance(value, (int, float)):
        return bool(value)
    text = str(value).strip().lower()
    if text in {"1", "true", "on", "yes", "open", "opened", "unlocked"}:
        return True
    if text in {"0", "false", "off", "no", "close", "closed", "locked"}:
        return False
    return None
