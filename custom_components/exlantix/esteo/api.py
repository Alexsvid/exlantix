"""Асинхронный клиент BFF ESTEO.

Запросы к ``backend.prod.esteo.ru`` идут с ``Authorization: Bearer``.
BFF отдаёт аккаунт, список автомобилей и телематический токен Chery, но
**не** real-time состояние. Состояние запрашивается напрямую из Chery TSP
(``tspconsole.chery.ru``) через :mod:`exlantix.tsp`.
"""

from __future__ import annotations

import logging
from datetime import datetime
from typing import Any

import aiohttp

from .auth import EsteoAuth, apply_tokens, token_set_from_payload
from .config import Settings
from .constants import (
    API_ACCOUNT,
    API_ACCOUNT_LOGIN,
    API_ACCOUNT_LOGOUT,
    API_REMOTE_ITEMS,
    API_USER_CARS,
    API_VEHICLE_AUTHORITY,
    API_VEHICLE_EVENTS,
    API_VEHICLE_SIM,
    API_VEHICLE_TASK,
    API_VEHICLES,
    DEFAULT_USER_AGENT,
    REQUEST_TIMEOUT,
)
from .errors import ApiError, AuthError, ConnectionError, ExlantixError
from .tsp import TspClient
from .util import deep_get, find_value, unwrap

_LOGGER = logging.getLogger(__name__)


class EsteoApi:
    """Клиент BFF ESTEO."""

    def __init__(
        self,
        settings: Settings,
        session: aiohttp.ClientSession | None = None,
        *,
        user_agent: str = DEFAULT_USER_AGENT,
    ) -> None:
        self.settings = settings
        self.user_agent = user_agent
        self._session = session
        self._owns_session = session is None

    # ── сессия ──────────────────────────────────────────────────────────────

    async def __aenter__(self) -> "EsteoApi":
        await self._get_session()
        return self

    async def __aexit__(self, *args: Any) -> None:
        await self.close()

    async def _get_session(self) -> aiohttp.ClientSession:
        if self._session is None or self._session.closed:
            self._session = aiohttp.ClientSession(
                timeout=aiohttp.ClientTimeout(total=REQUEST_TIMEOUT),
                headers={"User-Agent": self.user_agent},
            )
            self._owns_session = True
        return self._session

    async def close(self) -> None:
        if self._session is not None and self._owns_session and not self._session.closed:
            await self._session.close()

    # ── токены ──────────────────────────────────────────────────────────────

    async def login(self, phone: str, password: str, *, web: bool = False) -> None:
        """Войти по телефону/паролю и сохранить токены в настройках.

        По умолчанию используется нативный ``/api/login`` (как в приложении);
        ``web=True`` — резервный вход через HTML-форму Remix.
        """
        async with EsteoAuth(self.settings, await self._get_session()) as auth:
            tokens = (
                await auth.login_web(phone, password)
                if web
                else await auth.login(phone, password)
            )
        apply_tokens(self.settings, tokens)

    async def refresh(self) -> None:
        """Обновить access_token по refresh_token."""
        if not self.settings.refresh_token:
            raise AuthError(
                "Нет refresh_token. Выполните: exlantix auth login --phone +7..."
            )
        async with EsteoAuth(self.settings, await self._get_session()) as auth:
            tokens = await auth.refresh(self.settings.refresh_token)
        apply_tokens(self.settings, tokens)
        _LOGGER.debug("Access token обновлён")

    async def _ensure_token(self) -> str:
        if not self.settings.access_token and not self.settings.refresh_token:
            raise AuthError(
                "Нет токена. Выполните: exlantix auth login --phone +7..."
            )
        if self.settings.token_expired() and self.settings.refresh_token:
            await self.refresh()
        if not self.settings.access_token:
            raise AuthError("Нет access_token.")
        return self.settings.access_token

    # ── низкий уровень ──────────────────────────────────────────────────────

    def _url(self, path: str, base_url: str | None = None) -> str:
        if path.startswith("http://") or path.startswith("https://"):
            return path
        return f"{(base_url or self.settings.base_url).rstrip('/')}{path}"

    async def request(
        self,
        method: str,
        path: str,
        *,
        base_url: str | None = None,
        params: dict[str, Any] | None = None,
        json_body: Any = None,
        auth: bool = True,
        retry_auth: bool = True,
    ) -> Any:
        session = await self._get_session()
        url = self._url(path, base_url)
        headers = {"Accept": "application/json"}
        if auth:
            headers["Authorization"] = f"Bearer {await self._ensure_token()}"

        kwargs: dict[str, Any] = {"headers": headers}
        if params:
            kwargs["params"] = {k: v for k, v in params.items() if v is not None}
        if json_body is not None:
            kwargs["json"] = json_body

        _LOGGER.debug("%s %s", method, url)
        try:
            async with session.request(method, url, **kwargs) as response:
                text = await response.text()
                if response.status in (401, 403):
                    if auth and retry_auth and self.settings.refresh_token:
                        await self.refresh()
                        return await self.request(
                            method,
                            path,
                            base_url=base_url,
                            params=params,
                            json_body=json_body,
                            auth=auth,
                            retry_auth=False,
                        )
                    raise AuthError(
                        f"{method} {path}: HTTP {response.status}"
                        + (f": {_short(text)}" if text else "")
                    )
                if response.status >= 400:
                    raise ApiError(
                        f"{method} {path}: HTTP {response.status}: {_short(text)}",
                        status=response.status,
                        body=text,
                    )
                if not text:
                    return {}
                try:
                    return await response.json(content_type=None)
                except ValueError:
                    return {"raw": text}
        except aiohttp.ClientError as exc:
            raise ConnectionError(f"{method} {path}: {exc}") from exc

    # ── данные ──────────────────────────────────────────────────────────────

    async def get_vehicles(self) -> list[dict[str, Any]]:
        """Список автомобилей со состоянием (``GET /telematics/v1/chery/vehicle``)."""
        payload = await self.request("GET", API_VEHICLES)
        vehicles = extract_vehicles(payload)
        if not vehicles:
            _LOGGER.warning("BFF вернул пустой список автомобилей: %s", str(payload)[:300])
        return vehicles

    async def get_user_cars(self) -> list[dict[str, Any]]:
        """Автомобили из профиля BFF (метаданные: модель, имя)."""
        payload = await self.request("GET", API_USER_CARS, params={"take": 50})
        return extract_vehicles(payload)

    async def get_account(self) -> dict[str, Any]:
        payload = await self.request("GET", API_ACCOUNT)
        data = unwrap(payload)
        return data if isinstance(data, dict) else {"raw": payload}

    async def account_login(self, login_dto: dict[str, Any] | None = None) -> Any:
        """Привязка/логин телематического аккаунта (формат уточняется)."""
        return await self.request(
            "POST", API_ACCOUNT_LOGIN, json_body=login_dto or {}
        )

    async def account_logout(self) -> Any:
        return await self.request("POST", API_ACCOUNT_LOGOUT, json_body={})

    async def get_vehicle(self, vin: str) -> dict[str, Any]:
        """Состояние одного автомобиля из общего списка."""
        vehicles = await self.get_vehicles()
        for vehicle in vehicles:
            if vehicle_vin(vehicle) == vin:
                return vehicle
        for vehicle in vehicles:
            if vehicle_vin(vehicle).endswith(vin):
                return vehicle
        raise ApiError(f"VIN {vin} не найден. Доступны: {', '.join(
            vehicle_vin(v) or '?' for v in vehicles
        ) or '—'}")

    async def ensure_telematics_token(self, *, force: bool = False) -> str:
        """Получить (при необходимости — обновить) токен Chery TSP.

        Схема приложения: ``GET /account`` → ``tUserId``,
        ``POST /account/login {token: <access_token>}`` → ``userToken``.
        Токен обновляется заранее, когда до истечения остаётся меньше месяца.
        """
        if not force and not self.settings.telematics_expired():
            return self.settings.telematics_token

        access_token = await self._ensure_token()
        account = await self.get_account()
        account_id = account.get("tUserId")
        if account_id is not None:
            self.settings.account_id = str(account_id)

        result = await self.account_login({"token": access_token})
        body = result.get("body") if isinstance(result, dict) else None
        if not isinstance(body, dict):
            body = result if isinstance(result, dict) else {}
        user_token = str(body.get("userToken") or "")
        if not user_token:
            raise ApiError("BFF не вернул телематический userToken.")
        self.settings.telematics_token = user_token
        self.settings.telematics_expires_at = _parse_expire_date(
            body.get("expireDate")
        )
        _LOGGER.debug(
            "Телематический токен получен, действует до %s",
            body.get("expireDate"),
        )
        return user_token

    async def get_realtime(self, vin: str, *, force_token: bool = False) -> dict[str, Any]:
        """Real-time состояние автомобиля напрямую из Chery TSP."""
        token = await self.ensure_telematics_token(force=force_token)
        async with TspClient(self.settings, await self._get_session()) as tsp:
            try:
                return await tsp.realtime(vin, token)
            except AuthError:
                if force_token:
                    raise
                _LOGGER.debug("TSP-токен отклонён, обновляю")
                token = await self.ensure_telematics_token(force=True)
                return await tsp.realtime(vin, token)

    async def get_status(
        self, vin: str, *, include_location: bool = True
    ) -> tuple[dict[str, Any], str]:
        """Вернуть ``(сырые данные real-time, источник)``."""
        return await self.get_realtime(vin), "tsp"

    async def get_sim_state(self, vin: str) -> Any:
        return await self.request("GET", API_VEHICLE_SIM, params={"vin": vin})

    async def get_authority(self, vin: str) -> Any:
        return await self.request("GET", API_VEHICLE_AUTHORITY, params={"vin": vin})

    async def get_remote_items(self, vin: str) -> Any:
        return await self.request("GET", API_REMOTE_ITEMS, params={"vin": vin})

    async def get_vehicle_task(self, vin: str) -> Any:
        return await self.request("GET", API_VEHICLE_TASK, params={"vin": vin})

    async def get_events(self, vin: str) -> Any:
        return await self.request("GET", API_VEHICLE_EVENTS, params={"vin": vin})

    async def raw_request(
        self,
        method: str,
        path: str,
        *,
        base_url: str | None = None,
        body: Any = None,
        params: dict[str, Any] | None = None,
    ) -> Any:
        """Сырой запрос для исследования API."""
        method = method.upper()
        return await self.request(
            method,
            path,
            base_url=base_url,
            params=params,
            json_body=body if method not in {"GET", "HEAD"} else None,
        )


# ── разбор ответов ───────────────────────────────────────────────────────────


def extract_vehicles(payload: Any) -> list[dict[str, Any]]:
    """Достать список автомобилей из ответа BFF любого конверта."""
    data = unwrap(payload)
    if isinstance(data, list):
        return [item for item in data if isinstance(item, dict)]
    if isinstance(data, dict):
        for key in ("list", "records", "vehicles", "rows", "cars", "items"):
            value = data.get(key)
            if isinstance(value, list):
                return [item for item in value if isinstance(item, dict)]
        # Один автомобиль в ответе.
        if vehicle_vin(data):
            return [data]
    return []


def vehicle_vin(vehicle: dict[str, Any]) -> str:
    if not isinstance(vehicle, dict):
        return ""
    value = deep_get(vehicle, "vin", "VIN")
    if value:
        return str(value)
    nested = find_value(vehicle, "vin")
    return str(nested) if nested else ""


def vehicle_name(vehicle: dict[str, Any]) -> str | None:
    value = find_value(
        vehicle,
        "nickname",
        "nickName",
        "vehicleName",
        "carName",
        "name",
    )
    return str(value) if value not in (None, "") else None


def vehicle_model(vehicle: dict[str, Any]) -> str | None:
    value = find_value(
        vehicle,
        "vehicleModel",
        "modelName",
        "seriesName",
        "model",
    )
    return str(value) if value not in (None, "") else None


def _parse_expire_date(value: Any) -> float:
    """Разобрать ``expireDate`` вида ``2027-05-31T19:05:47.279Z``."""
    if not value:
        return 0.0
    text = str(value).strip()
    if text.endswith("Z"):
        text = text[:-1] + "+00:00"
    try:
        return datetime.fromisoformat(text).timestamp()
    except ValueError:
        return 0.0


def _short(text: str) -> str:
    text = text.strip().replace("\n", " ")
    return text[:300]
