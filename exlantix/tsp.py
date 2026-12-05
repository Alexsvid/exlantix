"""Прямой клиент Chery TSP для real-time телеметрии.

Приложение ESTEO не получает состояние автомобиля из BFF: оно инициализирует
нативный Chery IOV SDK и ходит в ``tspconsole.chery.ru`` напрямую. Схема
запроса восстановлена из ``h/ldkb.java`` (CVNetManager):

* ``POST /asr/manager/realtime``;
* заголовки ``Authorization: <userToken>``, ``timestamp`` (мс),
  ``x-TenantId`` (может быть пустым);
* тело ``{"vin": ..., "appId": ..., "sign": ...}``.

Подпись (tagEncrypt=1) — HMAC-SHA256, ключ — чётные символы ``APP_SECRET``::

    data = "".join(f"{k}={v}&" for k in sorted(params) if v is not None)
    data += f"secretKey={key}&timestamp={ts}"           # tag 1
    # для tag 2 дополнительно: &nonce=<nonce>
    sign = HMAC-SHA256(key, data).hex().upper()

В приложении для РФ включён tag 1 (без nonce). Сервер принимает и tag 2,
поэтому при ошибке подписи клиент один раз повторяет запрос с nonce.
"""

from __future__ import annotations

import hashlib
import hmac
import json
import logging
import random
import time
from typing import Any

import aiohttp

from .config import Settings
from .constants import REQUEST_TIMEOUT, TSP_REALTIME_PATH
from .errors import ApiError, AuthError, ConnectionError

_LOGGER = logging.getLogger(__name__)


def even_secret(secret: str) -> str:
    """Ключ подписи: каждый второй символ ``APP_SECRET`` (индексы 0, 2, 4…)."""
    return secret[::2]


def make_nonce() -> str:
    """Nonce приложения — 18 случайных цифр."""
    return "".join(str(random.randint(0, 9)) for _ in range(18))


def sign(
    params: dict[str, Any],
    timestamp: int,
    nonce: str | None = None,
    *,
    secret: str,
) -> str:
    """Подпись HMAC-SHA256 (tag 1 — без nonce, tag 2 — с nonce)."""
    key = even_secret(secret)
    data = "".join(
        f"{name}={params[name]}&"
        for name in sorted(params)
        if params[name] is not None
    )
    if nonce is not None:
        data += f"secretKey={key}&nonce={nonce}&timestamp={timestamp}"
    else:
        data += f"secretKey={key}&timestamp={timestamp}"
    return hmac.new(
        key.encode("utf-8"), data.encode("utf-8"), hashlib.sha256
    ).hexdigest().upper()


class TspClient:
    """Минимальный клиент Chery TSP (только чтение состояния)."""

    def __init__(
        self,
        settings: Settings,
        session: aiohttp.ClientSession | None = None,
    ) -> None:
        self.settings = settings
        self._session = session
        self._owns_session = session is None

    async def __aenter__(self) -> "TspClient":
        await self._get_session()
        return self

    async def __aexit__(self, *args: Any) -> None:
        await self.close()

    async def _get_session(self) -> aiohttp.ClientSession:
        if self._session is None or self._session.closed:
            self._session = aiohttp.ClientSession(
                timeout=aiohttp.ClientTimeout(total=REQUEST_TIMEOUT),
            )
            self._owns_session = True
        return self._session

    async def close(self) -> None:
        if (
            self._session is not None
            and self._owns_session
            and not self._session.closed
        ):
            await self._session.close()

    def _url(self) -> str:
        return f"{self.settings.tsp_base_url.rstrip('/')}{TSP_REALTIME_PATH}"

    async def realtime(self, vin: str, token: str) -> dict[str, Any]:
        """Вернуть ``body`` ответа ``/asr/manager/realtime``.

        Сначала используется схема из конфига (для РФ — tag 1). Если сервер
        отклонил подпись, один раз пробуем tag 2 (с ``nonce``).
        """
        tag = self.settings.tsp_tag_encrypt or "1"
        try:
            return await self._realtime(vin, token, tag)
        except (ApiError, AuthError):
            if tag == "2":
                raise
            _LOGGER.debug("Подпись tag %s отклонена, пробую tag 2", tag)
            return await self._realtime(vin, token, "2")

    async def _realtime(self, vin: str, token: str, tag: str) -> dict[str, Any]:
        timestamp = int(time.time() * 1000)
        nonce = make_nonce() if tag == "2" else None
        params: dict[str, Any] = {
            "vin": vin,
            "appId": self.settings.tsp_app_id,
        }
        params["sign"] = sign(
            params,
            timestamp,
            nonce,
            secret=self.settings.tsp_app_secret,
        )
        headers = {
            "Authorization": token,
            "timestamp": str(timestamp),
            "x-TenantId": self.settings.tenant_id or "",
            "Content-Type": "application/json; charset=utf-8",
            "Accept": "application/json",
        }
        if nonce is not None:
            headers["nonce"] = nonce

        session = await self._get_session()
        _LOGGER.debug("POST %s (vin=%s, tag=%s)", self._url(), vin, tag)
        try:
            async with session.post(
                self._url(), json=params, headers=headers
            ) as response:
                text = await response.text()
                status = response.status
        except aiohttp.ClientError as exc:
            raise ConnectionError(f"TSP realtime: {exc}") from exc

        if status in (401, 403):
            raise AuthError(
                f"TSP отклонил телематический токен (HTTP {status}). "
                "Повторите: exlantix account login"
            )
        if status >= 400:
            raise ApiError(
                f"TSP realtime: HTTP {status}: {_short(text)}",
                status=status,
                body=text,
            )

        try:
            payload = json.loads(text)
            if not isinstance(payload, dict):
                raise ValueError("ожидался JSON-объект")
        except ValueError as exc:
            raise ApiError(f"TSP вернул не JSON: {_short(text)}") from exc

        code = str(payload.get("code") or "")
        if code and code != "000000":
            reason = payload.get("reason") or payload.get("message") or ""
            raise ApiError(
                f"TSP realtime: код {code}"
                + (f": {reason}" if reason else ""),
                body=text,
            )
        body = payload.get("body")
        if isinstance(body, dict):
            return body
        return payload


def _short(text: str) -> str:
    return text.strip().replace("\n", " ")[:300]
