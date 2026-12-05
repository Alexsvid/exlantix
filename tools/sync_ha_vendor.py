#!/usr/bin/env python3
"""Синхронизировать клиент ESTEO/TSP в HA-компонент.

Клиент живёт в пакете ``exlantix`` (CLI), а HACS-компонент должен быть
самодостаточным, поэтому файлы копируются в
``custom_components/exlantix/esteo``.

Запуск::

    python tools/sync_ha_vendor.py
"""

from __future__ import annotations

import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCE = ROOT / "exlantix"
TARGET = ROOT / "custom_components" / "exlantix" / "esteo"

FILES = (
    "api.py",
    "auth.py",
    "config.py",
    "constants.py",
    "errors.py",
    "stats.py",
    "telemetry.py",
    "tsp.py",
    "util.py",
)

HEADER = '''"""Vendored ESTEO/TSP client.

Код синхронизируется из пакета ``exlantix`` в корне репозитория
(``tools/sync_ha_vendor.py``). В HACS компонент должен быть
самодостаточным, поэтому клиент лежит внутри интеграции.
"""
'''


def main() -> None:
    TARGET.mkdir(parents=True, exist_ok=True)
    (TARGET / "__init__.py").write_text(HEADER, encoding="utf-8")
    for name in FILES:
        shutil.copyfile(SOURCE / name, TARGET / name)
        print(f"copied {name}")


if __name__ == "__main__":
    main()
