"""Статические проверки HA-компонента (без установленного Home Assistant)."""

from __future__ import annotations

import ast
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
COMPONENT = ROOT / "custom_components" / "exlantix"
VENDORED = (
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


def _keys(value: object, prefix: str = "") -> set[str]:
    result: set[str] = set()
    if isinstance(value, dict):
        for key, item in value.items():
            path = f"{prefix}.{key}" if prefix else key
            result.add(path)
            result |= _keys(item, path)
    return result


def test_vendored_client_matches_package() -> None:
    for name in VENDORED:
        source = (ROOT / "exlantix" / name).read_text(encoding="utf-8")
        vendored = (COMPONENT / "esteo" / name).read_text(encoding="utf-8")
        assert source == vendored, f"{name} не синхронизирован"


def test_manifest_domain_matches_folder() -> None:
    manifest = json.loads((COMPONENT / "manifest.json").read_text(encoding="utf-8"))
    assert manifest["domain"] == COMPONENT.name
    assert manifest["config_flow"] is True


def test_translations_have_same_keys() -> None:
    base = json.loads((COMPONENT / "strings.json").read_text(encoding="utf-8"))
    base_keys = _keys(base)
    for language in ("en", "ru"):
        translation = json.loads(
            (COMPONENT / "translations" / f"{language}.json").read_text(encoding="utf-8")
        )
        assert _keys(translation) == base_keys, f"рассинхронизация {language}.json"


def _translation_keys(module: str) -> set[str]:
    tree = ast.parse((COMPONENT / module).read_text(encoding="utf-8"))
    keys: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Call):
            for keyword in node.keywords:
                if keyword.arg != "translation_key":
                    continue
                if isinstance(keyword.value, ast.Constant):
                    keys.add(str(keyword.value.value))
        elif isinstance(node, ast.Assign):
            for target in node.targets:
                if isinstance(node.value, ast.Constant) and (
                    (isinstance(target, ast.Attribute) and target.attr == "_attr_translation_key")
                    or (isinstance(target, ast.Name) and target.id == "_attr_translation_key")
                ):
                    keys.add(str(node.value.value))
    return keys


def test_entity_translations_cover_platforms() -> None:
    strings = json.loads((COMPONENT / "strings.json").read_text(encoding="utf-8"))
    entities = strings["entity"]
    assert _translation_keys("sensor.py") == set(entities["sensor"])
    assert _translation_keys("binary_sensor.py") == set(entities["binary_sensor"])
    assert _translation_keys("device_tracker.py") == set(entities["device_tracker"])
