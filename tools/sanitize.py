#!/usr/bin/env python3
"""Обезличивание вывода ``exlantix`` перед публикацией.

Скрипт сохраняет структуру ответа (имена полей, типы, длины строк), но
вырезает значения, которые могут быть секретами или персональными данными:
токены, пароли, ``tUserId``/``accountId``, VIN, телефон, координаты, подписи.

Использование::

    exlantix account --json | python tools/sanitize.py
    python tools/sanitize.py response.json
    python tools/sanitize.py --text some.log

Если на вход подан не JSON, скрипт работает в текстовом режиме и вырезает
секреты регулярными выражениями.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from typing import Any

# Ключи (в нормализованном виде: нижний регистр, без ``_``/``-``/пробелов),
# значения которых считаются секретными.
SENSITIVE_EXACT = {
    "token",
    "accesstoken",
    "refreshtoken",
    "idtoken",
    "usertoken",
    "sessiontoken",
    "authorization",
    "cookie",
    "setcookie",
    "password",
    "passwd",
    "secret",
    "clientsecret",
    "tuserid",
    "accountid",
    "userid",
    "deviceid",
    "imei",
    "iccid",
    "imsi",
    "msisdn",
    "simid",
    "sn",
    "serial",
    "serialnumber",
    "vin",
    "phone",
    "mobile",
    "phonenumber",
    "lat",
    "lon",
    "lng",
    "latitude",
    "longitude",
    "coordinate",
    "coordinates",
    "gps",
    "sign",
    "signature",
    "csrf",
    "csrftoken",
    "email",
    "firstname",
    "lastname",
    "middlename",
    "fullname",
    "nickname",
    "birthdate",
    "birthday",
    "passport",
    "inn",
    "snils",
    "address",
}

# Подстроки, которых достаточно для признания ключа секретным.
SENSITIVE_PARTS = (
    "password",
    "secret",
    "token",
    "authorization",
    "cookie",
    "tuserid",
    "accountid",
    "latitude",
    "longitude",
    "vin",
    "phone",
    "mobile",
)

# Безобидные ключи, которые не надо скрывать, хотя они содержат подстроку.
SAFE_EXACT = {
    "tokentype",
    "expiresin",
    "expiresat",
    "expiredate",
    "tokenexpiration",
    "haspassword",
    "passwordset",
    "phoneverified",
}

JWT_RE = re.compile(r"^eyJ[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+\.[A-Za-z0-9_-]*$")
HEX_RE = re.compile(r"^[0-9a-fA-F]{32,}$")
PHONE_RE = re.compile(r"^\+?\d{10,15}$")
VIN_RE = re.compile(r"^[A-HJ-NPR-Z0-9]{17}$")


def normalize_key(key: str) -> str:
    return re.sub(r"[\s_\-]+", "", key).lower()


def is_sensitive_key(key: str) -> bool:
    norm = normalize_key(key)
    if norm in SAFE_EXACT:
        return False
    if norm in SENSITIVE_EXACT:
        return True
    return any(part in norm for part in SENSITIVE_PARTS)


def looks_sensitive(value: str) -> bool:
    """Похоже ли строковое значение на секрет/ПДн само по себе."""
    value = value.strip()
    if not value:
        return False
    return bool(
        JWT_RE.match(value)
        or HEX_RE.match(value)
        or PHONE_RE.match(value)
        or VIN_RE.match(value)
    )


def placeholder(value: Any, *, kind: str) -> str:
    if isinstance(value, str):
        return f"<redacted:{kind}:len={len(value)}>"
    if isinstance(value, bool):
        return f"<redacted:{kind}:bool>"
    if isinstance(value, (int, float)):
        return f"<redacted:{kind}:number>"
    return f"<redacted:{kind}>"


def sanitize(value: Any, key: str = "") -> Any:
    sensitive = bool(key) and is_sensitive_key(key)

    if isinstance(value, dict):
        return {k: sanitize(v, k) for k, v in value.items()}

    if isinstance(value, list):
        return [sanitize(item, key) for item in value]

    if sensitive:
        return placeholder(value, kind=key or "value")

    if isinstance(value, str) and looks_sensitive(value):
        return placeholder(value, kind=key or "value")

    return value


def sanitize_text(text: str) -> str:
    """Текстовая страховка для не-JSON вывода."""
    # Authorization: Bearer ...
    text = re.sub(
        r"(?i)(authorization\s*[:=]\s*)(?:bearer\s+)?\S+",
        r"\1<redacted>",
        text,
    )
    # key: value / key=value для чувствительных ключей.
    key_re = "|".join(
        sorted(
            {re.escape(k) for k in SENSITIVE_EXACT}
            | {"access_token", "refresh_token", "id_token", "user_token"},
            key=len,
            reverse=True,
        )
    )
    text = re.sub(
        rf"(?i)\b({key_re})\b(\s*[:=]\s*)(\"[^\"]*\"|'[^']*'|\([^)]*\)|[^\s,;}}]+)",
        r"\1\2<redacted>",
        text,
    )
    # Значения-паттерны.
    text = JWT_RE.sub("<redacted:jwt>", text)
    text = re.sub(r"\b[0-9a-fA-F]{32,}\b", "<redacted:hex>", text)
    text = re.sub(r"\b[A-HJ-NPR-Z0-9]{17}\b", "<redacted:vin>", text)
    text = re.sub(r"(?<!\d)\+?\d{10,15}(?!\d)", "<redacted:phone>", text)
    return text


def sanitize_any(raw: str) -> str:
    stripped = raw.strip()
    if not stripped:
        return raw

    # Один JSON-документ.
    try:
        data = json.loads(stripped)
    except json.JSONDecodeError:
        data = None
    else:
        return json.dumps(sanitize(data), ensure_ascii=False, indent=2)

    # NDJSON: каждая непустая строка — отдельный JSON.
    lines = [line for line in raw.splitlines() if line.strip()]
    if lines:
        parsed: list[Any] = []
        ok = True
        for line in lines:
            try:
                parsed.append(json.loads(line))
            except json.JSONDecodeError:
                ok = False
                break
        if ok:
            return "\n".join(
                json.dumps(sanitize(item), ensure_ascii=False) for item in parsed
            )

    return sanitize_text(raw)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Обезличить вывод exlantix")
    parser.add_argument("files", nargs="*", help="JSON-файлы (по умолчанию stdin)")
    parser.add_argument(
        "--text", action="store_true", help="принудительно текстовый режим"
    )
    args = parser.parse_args(argv)

    if not args.files:
        raw = sys.stdin.read()
        print(sanitize_text(raw) if args.text else sanitize_any(raw))
        return 0

    for path in args.files:
        try:
            raw = open(path, encoding="utf-8").read()
        except OSError as exc:
            print(f"{path}: {exc}", file=sys.stderr)
            return 1
        print(sanitize_text(raw) if args.text else sanitize_any(raw))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
