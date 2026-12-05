#!/usr/bin/env python3
"""Диагностика нативного входа ESTEO через ``POST /api/login``.

Повторяет путь мобильного приложения:

1. Hydra ``/oauth2/auth`` → ``login_challenge``.
2. Kratos ``/self-service/login/api`` → нативный ``flowId``.
3. ``POST https://idp.prod.esteo.ru/api/login`` с телом
   ``{loginChallengeId, flowId, phone, password, acceptedPolicies}``.

Пароль запрашивается скрыто, никуда не сохраняется. Сырой ответ пишется в
``captures/native_login_raw.json`` (каталог в ``.gitignore``), обезличенный —
в ``captures/safe/native_login.json``.

Запуск::

    .venv/bin/python tools/native_login.py --phone +79991234567
"""

from __future__ import annotations

import argparse
import asyncio
import getpass
import json
import sys
from pathlib import Path

import aiohttp

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from exlantix.auth import (  # noqa: E402
    EsteoAuth,
    build_authorize_url,
    parse_login_page,
    pkce_pair,
    prettify_phone,
)
from exlantix.config import Settings  # noqa: E402
from tools.sanitize import sanitize  # noqa: E402

IDP = "https://idp.prod.esteo.ru"
NATIVE_FLOW = f"{IDP}/self-service/login/api"
NATIVE_LOGIN = f"{IDP}/api/login"
ACCEPTED_POLICIES = ["privacy", "mobile_license", "mobile"]


async def main() -> int:
    parser = argparse.ArgumentParser(description="Нативный вход ESTEO (/api/login)")
    parser.add_argument("--phone", required=True, help="номер телефона")
    parser.add_argument("--password", help="пароль (иначе будет запрошен скрыто)")
    args = parser.parse_args()

    phone = prettify_phone(args.phone)
    password = args.password or getpass.getpass("Пароль ESTEO: ")

    settings = Settings()
    headers = {
        "User-Agent": "ESTEO/1.2.9 (Android 14; arm64-v8a)",
        "x-brand": "esteo",
        "x-platform": "android",
        "Accept": "application/json",
    }

    async with aiohttp.ClientSession(headers=headers) as session:
        auth = EsteoAuth(settings, session)
        verifier, challenge = pkce_pair()
        authorize_url = build_authorize_url(
            verifier=verifier, challenge=challenge, state="diagnostics-state", settings=settings
        )

        # 1. login_challenge
        login_url, _html = await auth._open_login_page(session, authorize_url)
        from urllib.parse import parse_qs, urlparse

        challenge_id = parse_qs(urlparse(login_url).query).get("login_challenge", [""])[0]
        print(f"login_challenge: {challenge_id[:16]}…")

        # 2. нативный flow
        async with session.get(NATIVE_FLOW, headers={"Accept": "application/json"}) as resp:
            flow = await resp.json()
        flow_id = flow.get("id", "")
        print(f"flowId: {flow_id}")

        # 3. нативный логин
        payload = {
            "loginChallengeId": challenge_id,
            "flowId": flow_id,
            "phone": phone,
            "password": password,
            "acceptedPolicies": ACCEPTED_POLICIES,
        }
        async with session.post(NATIVE_LOGIN, json=payload) as resp:
            status = resp.status
            text = await resp.text()

    print(f"\nHTTP {status}")
    try:
        body = json.loads(text)
    except json.JSONDecodeError:
        print(text[:2000])
        return 0

    raw_path = ROOT / "captures" / "native_login_raw.json"
    raw_path.parent.mkdir(parents=True, exist_ok=True)
    raw_path.write_text(json.dumps(body, ensure_ascii=False, indent=2), encoding="utf-8")

    safe_path = ROOT / "captures" / "safe" / "native_login.json"
    safe_path.parent.mkdir(parents=True, exist_ok=True)
    safe = sanitize(body)
    safe_path.write_text(json.dumps(safe, ensure_ascii=False, indent=2), encoding="utf-8")

    print(json.dumps(safe, ensure_ascii=False, indent=2))
    print(f"\nОбезличенный ответ: {safe_path}")
    return 0 if status == 200 else 1


if __name__ == "__main__":
    raise SystemExit(asyncio.run(main()))
