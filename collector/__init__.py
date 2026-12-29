"""Внешний коллектор истории Home Assistant для Exlantix ET.

Пакет не подключается к Home Assistant при импорте и не содержит секретов.
Рабочий запуск выполняется на HTPC, где задан URL HA и токен в переменной
окружения.
"""

from __future__ import annotations

__all__ = ["__version__"]

__version__ = "0.3.0"
