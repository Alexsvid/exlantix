"""mitmproxy-аддон: складывает запросы приложения EXLANTIX в JSONL.

Запуск:

    mitmproxy -s tools/mitm_capture.py

или без UI:

    mitmdump -s tools/mitm_capture.py -w captures/exlantix.mitm

Настройте на телефоне/эмуляторе прокси на IP компьютера:8080 и установите
сертификат mitmproxy. Для Android 7+ сертификат нужно положить в системные
(нужен root или эмулятор с writable system).

Захваченные файлы помогут определить:
* реальный TSP-хост и пути телеметрии/команд;
* TENANT-ID / TENANT-CODE / DEPT-ID / channelId;
* секрет подписи, если он отличается от европейского;
* формат ответа queryList и realtime.
"""

from __future__ import annotations

import json
import os
import time
from pathlib import Path

from mitmproxy import ctx, http

TARGET_PARTS = (
    "mobile-bff.exeed.ru",
    "exeed.ru",
    "chery.ru",
    "simbalink",
)

OUT_DIR = Path(os.environ.get("EXLANTIX_CAPTURE_DIR", "captures"))
OUT_FILE = OUT_DIR / "exlantix-requests.jsonl"


def _redact(headers: dict[str, str]) -> dict[str, str]:
    result = {}
    for key, value in headers.items():
        if key.lower() == "authorization" and len(value) > 24:
            result[key] = value[:16] + "…" + value[-8:]
        else:
            result[key] = value
    return result


def request(flow: http.HTTPFlow) -> None:
    host = flow.request.pretty_host
    if not any(part in host for part in TARGET_PARTS):
        return

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    try:
        body = flow.request.get_text(strict=False)
    except Exception:  # noqa: BLE001
        body = "<binary>"

    record = {
        "ts": time.strftime("%Y-%m-%dT%H:%M:%S"),
        "method": flow.request.method,
        "scheme": flow.request.scheme,
        "host": host,
        "path": flow.request.path,
        "headers": _redact(dict(flow.request.headers)),
        "body": body[:4000] if body else "",
    }
    with OUT_FILE.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(record, ensure_ascii=False) + "\n")

    ctx.log.info(
        "EXLANTIX %s %s%s", flow.request.method, host, flow.request.path
    )
