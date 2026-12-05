#!/usr/bin/env python3
"""Проверка подписи и подбор TENANT/DEPT для mobile-bff.exeed.ru.

Стандартная библиотека, без зависимостей:

    python3 tools/probe_env.py \
        --secret "<signing-secret>" \
        --tenant EXLANTIX --dept 48 --version 1.1.5

Скрипт пробует несколько вариантов заголовка ``url`` и печатает HTTP-код.
Цель — найти 200 на ``/api/tsp/v1/app/env/defaultEnv``. Если везде 401,
секрет подписи отличается: его нужно достать из трафика/бинаря.
"""

from __future__ import annotations

import argparse
import hashlib
import itertools
import json
import time
import urllib.error
import urllib.request

BASE = "https://mobile-bff.exeed.ru"
PATH = "/api/tsp/v1/app/env/defaultEnv"
URL_VARIANTS = [
    "/v1/app/env/defaultEnv",
    "tsp/v1/app/env/defaultEnv",
    "/api/tsp/v1/app/env/defaultEnv",
]


def signature(secret: str, nonce: str, url: str, ts: int) -> str:
    return hashlib.sha256(f"{secret}{nonce}{url}{ts}".encode()).hexdigest()


def probe(
    *,
    secret: str,
    nonce: str,
    tenant_id: str,
    tenant_code: str,
    dept: str,
    version: str,
    url: str,
) -> tuple[int, str]:
    ts = int(time.time() * 1000)
    headers = {
        "signature": signature(secret, nonce, url, ts),
        "nonce": nonce,
        "url": url,
        "timestamp": str(ts),
        "contentType": "application/json; charset=UTF-8",
        "agent": "android",
        "version": version,
        "DEPT-ID": dept,
        "TENANT-ID": tenant_id,
        "TENANT-CODE": tenant_code,
        "CLIENT-TOC": "Y",
        "Accept": "application/json",
        "User-Agent": "Exlantix/1.1.5 Flutter/Dio",
    }
    request = urllib.request.Request(BASE + PATH, headers=headers)
    try:
        with urllib.request.urlopen(request, timeout=15) as response:
            return response.status, response.read(2000).decode("utf-8", "replace")
    except urllib.error.HTTPError as exc:
        return exc.code, exc.read(2000).decode("utf-8", "replace")
    except Exception as exc:  # noqa: BLE001
        return 0, str(exc)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--secret", required=True)
    parser.add_argument("--nonce", default="chery_legend_h5")
    parser.add_argument("--tenant", default="EXLANTIX")
    parser.add_argument("--tenant-code", default=None)
    parser.add_argument("--dept", default="48")
    parser.add_argument("--version", default="1.1.5")
    parser.add_argument(
        "--all", action="store_true", help="перебрать типовые TENANT/DEPT"
    )
    args = parser.parse_args()

    tenants = [args.tenant] if not args.all else [
        "EXLANTIX",
        "EXEED",
        "CHERY",
        "OMODA",
        "300001",
        "100",
        "48",
        "7",
    ]
    depts = [args.dept] if not args.all else ["48", "7", "1", "100"]
    versions = [args.version] if not args.all else ["1.1.5", "1.0.6"]

    best = None
    for url, tenant, dept, version in itertools.product(
        URL_VARIANTS, tenants, depts, versions
    ):
        code, body = probe(
            secret=args.secret,
            nonce=args.nonce,
            tenant_id=tenant,
            tenant_code=args.tenant_code or tenant,
            dept=dept,
            version=version,
            url=url,
        )
        print(f"{code:>3} url={url:<28} tenant={tenant:<9} dept={dept:<4} v={version}")
        if code and code != 401:
            print(body)
            best = (code, body)
            if code == 200:
                return
    if best is None:
        print("\nВсе варианты дали 401. Секрет подписи, скорее всего, другой.")
        print("Смотрите docs/reverse-engineering.md, раздел «Если 401».")
    else:
        print("\nЛучший ответ:", json.dumps(best, ensure_ascii=False))


if __name__ == "__main__":
    main()
