"""Авторизация ESTEO: OAuth2 Authorization Code + PKCE.

Схема (подтверждена по APK и живому серверу):

1. ``GET /oauth2/auth`` с PKCE → 302 на ``idp.prod.esteo.ru/login``.
2. Страница логина (Remix) отдаёт CSRF-токен в ``window.__remixContext``.
3. ``POST`` на ту же страницу с полями ``phone``, ``password``, ``csrf_token``.
   Remix проксирует ввод в Ory Kratos.
4. После успеха Hydra возвращает ``302`` на ``https://app.omoda.dev/auth#code=...``.
5. ``POST /oauth2/token`` с ``code`` и ``code_verifier`` даёт
   ``access_token`` / ``refresh_token``.
"""

from __future__ import annotations

import base64
import hashlib
import json
import logging
import re
import secrets
import time
from dataclasses import dataclass
from typing import Any
from urllib.parse import parse_qs, urlencode, urljoin, urlparse

import aiohttp

from .config import Settings
from .constants import (
    AUTHORIZE_PATH,
    DEFAULT_AUDIENCE,
    DEFAULT_BRAND,
    DEFAULT_CLIENT_ID,
    DEFAULT_REDIRECT_URI,
    DEFAULT_SCOPE,
    DEFAULT_USER_AGENT,
    NATIVE_ACCEPTED_POLICIES,
    NATIVE_FLOW_PATH,
    NATIVE_LOGIN_HEADERS,
    NATIVE_LOGIN_PATH,
    REQUEST_TIMEOUT,
    TOKEN_PATH,
)
from .errors import AuthError, ConnectionError, ConsentRequired

_LOGGER = logging.getLogger(__name__)

_REMIX_MARKER = "window.__remixContext"
_SCRIPT_END = "</script>"

#: Коды Kratos, которые встречаются на экране логина.
_KRATOS_MESSAGES = {
    "4000006": "Неверный телефон или пароль.",
    "4000001": "Некорректный запрос к серверу авторизации.",
    "4000007": "Аккаунт уже существует.",
    "4000010": "Аккаунт не активирован.",
    "4000015": "Слишком много попыток, попробуйте позже.",
}


@dataclass
class TokenSet:
    access_token: str
    refresh_token: str = ""
    token_type: str = "Bearer"
    expires_at: float = 0.0
    scope: str = ""
    session_token: str = ""

    @property
    def expires_in(self) -> int:
        return max(0, int(self.expires_at - time.time())) if self.expires_at else 0


# ── PKCE и URL ───────────────────────────────────────────────────────────────


def s256_challenge(verifier: str) -> str:
    digest = hashlib.sha256(verifier.encode("ascii")).digest()
    return base64.urlsafe_b64encode(digest).rstrip(b"=").decode("ascii")


def pkce_pair() -> tuple[str, str]:
    """Вернуть ``(verifier, challenge)`` для S256."""
    verifier = secrets.token_urlsafe(64)
    return verifier, s256_challenge(verifier)


def build_authorize_url(
    *,
    verifier: str,
    challenge: str,
    state: str,
    settings: Settings,
) -> str:
    params = {
        "client_id": settings.client_id or DEFAULT_CLIENT_ID,
        "response_type": "code",
        "scope": settings.scope or DEFAULT_SCOPE,
        "redirect_uri": settings.redirect_uri or DEFAULT_REDIRECT_URI,
        "state": state,
        "code_challenge": challenge,
        "code_challenge_method": "S256",
        "response_mode": "fragment",
        "access_type": "offline",
        "audience": settings.audience or DEFAULT_AUDIENCE,
        "brand": settings.brand or DEFAULT_BRAND,
    }
    return f"{settings.idp_url.rstrip('/')}{AUTHORIZE_PATH}?{urlencode(params)}"


def code_from_redirect(location: str, redirect_uri: str) -> str | None:
    """Достать ``code`` из fragment/query редиректа OAuth."""
    parsed = urlparse(location)
    if not location.startswith(redirect_uri.split("#")[0].split("?")[0]):
        return None
    data = parse_qs(parsed.fragment or parsed.query)
    values = data.get("code") or []
    if not values:
        return None
    if data.get("error"):
        raise AuthError(
            f"OAuth вернул ошибку: {data['error'][0]} "
            f"{data.get('error_description', [''])[0]}".strip()
        )
    return values[0]


def prettify_phone(phone: str) -> str:
    """Привести номер к виду, который отправляет приложение: ``+7 (999) 123-45-67``.

    IDP хранит идентификатор Kratos именно в этом «красивом» формате (так его
    показывает и ``/api/recover``), а не в компактном ``+79991234567``.
    Поэтому перед отправкой формы номер нужно нормализовать.
    """
    digits = re.sub(r"\D", "", phone or "")
    if len(digits) == 11 and digits[0] in "78":
        digits = digits[1:]
    if len(digits) == 10:
        return (
            f"+7 ({digits[0:3]}) {digits[3:6]}-{digits[6:8]}-{digits[8:10]}"
        )
    return phone


def parse_login_page(html: str) -> tuple[str, str]:
    """Вернуть ``(csrf_token, return_url)`` из Remix-контекста страницы логина."""
    start = html.find(_REMIX_MARKER)
    if start < 0:
        raise AuthError("Страница логина не похожа на Remix (нет __remixContext).")
    start = html.find("=", start) + 1
    end = html.find(_SCRIPT_END, start)
    if end < 0:
        raise AuthError("Не удалось разобрать __remixContext.")
    raw = html[start:end].strip().rstrip(";")
    try:
        context = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise AuthError(f"Некорректный __remixContext: {exc}") from exc

    loader = context.get("state", {}).get("loaderData", {})
    token = _find_key(loader, "token")
    if not token:
        raise AuthError("На странице логина нет CSRF-токена.")
    return_url = _find_key(loader, "return") or ""
    return str(token), str(return_url)


def _find_key(node: Any, key: str) -> Any:
    if isinstance(node, dict):
        if key in node and node[key]:
            return node[key]
        for value in node.values():
            found = _find_key(value, key)
            if found is not None:
                return found
    return None


def _short_error(html: str) -> str:
    for code, message in _KRATOS_MESSAGES.items():
        if code in html:
            return message
    # Remix отдаёт ошибки в actionData / errors.
    for pattern in (
        r'"message"\s*:\s*"([^"]{3,200})"',
        r'"error"\s*:\s*"([^"]{3,200})"',
    ):
        match = re.search(pattern, html)
        if match:
            return match.group(1)
    text = re.sub(r"<[^>]+>", " ", html)
    text = re.sub(r"\s+", " ", text).strip()
    return text[:200] or "неизвестная ошибка"


def _native_error(body: str, status: int) -> str:
    """Разобрать ошибку ``/api/login`` и вернуть понятное сообщение."""
    try:
        data = json.loads(body)
    except json.JSONDecodeError:
        return f"Нативный вход: HTTP {status}: {_short_error(body)}"

    errors = (
        data.get("error", {}).get("flowErrors", {}).get("root", [])
        if isinstance(data.get("error"), dict)
        else []
    )
    for item in errors:
        code = str(item.get("id", ""))
        if code in _KRATOS_MESSAGES:
            return _KRATOS_MESSAGES[code]
    message = data.get("message")
    if message:
        return f"Нативный вход: {message}"
    return f"Нативный вход: HTTP {status}"


class EsteoAuth:
    """Вход по телефону/паролю и обновление токенов."""

    def __init__(
        self,
        settings: Settings,
        session: aiohttp.ClientSession | None = None,
    ) -> None:
        self.settings = settings
        self._session = session
        self._owns_session = session is None

    async def __aenter__(self) -> "EsteoAuth":
        await self._get_session()
        return self

    async def __aexit__(self, *args: Any) -> None:
        await self.close()

    async def _get_session(self) -> aiohttp.ClientSession:
        if self._session is None or self._session.closed:
            self._session = aiohttp.ClientSession(
                timeout=aiohttp.ClientTimeout(total=REQUEST_TIMEOUT),
                headers={"User-Agent": DEFAULT_USER_AGENT},
            )
            self._owns_session = True
        return self._session

    async def close(self) -> None:
        if self._session is not None and self._owns_session and not self._session.closed:
            await self._session.close()

    # ── вход ────────────────────────────────────────────────────────────────

    async def login(self, phone: str, password: str) -> TokenSet:
        """Основной вход — как в мобильном приложении (``POST /api/login``).

        Нативный endpoint сам находит пользователя по телефону и подставляет
        его настоящий Kratos-идентификатор, поэтому он надёжнее веб-формы,
        которая передаёт телефон в Kratos напрямую.
        """
        return await self.login_native(phone, password)

    async def login_native(self, phone: str, password: str) -> TokenSet:
        """Вход через ``POST /api/login`` (путь мобильного приложения)."""
        session = await self._get_session()
        verifier, challenge = pkce_pair()
        state = secrets.token_urlsafe(16)
        authorize_url = build_authorize_url(
            verifier=verifier, challenge=challenge, state=state, settings=self.settings
        )

        login_url, _html = await self._open_login_page(session, authorize_url)
        challenge_id = parse_qs(urlparse(login_url).query).get(
            "login_challenge", [""]
        )[0]
        if not challenge_id:
            raise AuthError("Hydra не вернула login_challenge.")

        flow_id = await self._create_native_flow(session)
        payload = {
            "loginChallengeId": challenge_id,
            "flowId": flow_id,
            "phone": prettify_phone(phone),
            "password": password,
            "acceptedPolicies": list(NATIVE_ACCEPTED_POLICIES),
        }
        headers = {
            **NATIVE_LOGIN_HEADERS,
            "Accept": "application/json",
        }
        url = f"{self.settings.idp_url.rstrip('/')}{NATIVE_LOGIN_PATH}"
        try:
            async with session.post(url, json=payload, headers=headers) as response:
                body = await response.text()
                if response.status != 200:
                    raise AuthError(_native_error(body, response.status))
                data = json.loads(body)
        except aiohttp.ClientError as exc:
            raise ConnectionError(f"Ошибка нативного входа: {exc}") from exc

        redirect_url = data.get("url")
        if not redirect_url:
            raise AuthError("Нативный вход не вернул URL для завершения OAuth.")
        session_token = str(data.get("sessionToken") or "")
        # Приложение передаёт сессию Kratos заголовком xSessionToken — по нему
        # consent-страница Hydra узнаёт пользователя и подтверждает доступ.
        code = await self._resolve_code(
            session,
            redirect_url,
            headers={"xSessionToken": session_token} if session_token else None,
        )
        tokens = await self.exchange_code(code, verifier)
        tokens.session_token = session_token
        _LOGGER.debug("Вход выполнен (native), токен до %s", tokens.expires_at)
        return tokens

    async def login_web(self, phone: str, password: str) -> TokenSet:
        """Резервный вход через HTML-форму Remix (без ``/api/login``)."""
        session = await self._get_session()
        verifier, challenge = pkce_pair()
        state = secrets.token_urlsafe(16)
        authorize_url = build_authorize_url(
            verifier=verifier, challenge=challenge, state=state, settings=self.settings
        )

        login_url, html = await self._open_login_page(session, authorize_url)
        token, _return_url = parse_login_page(html)

        form = {
            "phone": prettify_phone(phone),
            "password": password,
            "csrf_token": token,
        }
        location = await self._submit_login(session, login_url, form)
        code = await self._resolve_code(session, location)
        tokens = await self.exchange_code(code, verifier)
        _LOGGER.debug("Вход выполнен (web), токен до %s", tokens.expires_at)
        return tokens

    async def _create_native_flow(self, session: aiohttp.ClientSession) -> str:
        """Создать нативный flow Kratos и вернуть его ``id``."""
        url = f"{self.settings.idp_url.rstrip('/')}{NATIVE_FLOW_PATH}"
        try:
            async with session.get(url, headers={"Accept": "application/json"}) as response:
                body = await response.text()
                if response.status != 200:
                    raise AuthError(
                        f"Kratos не создал нативный flow: HTTP {response.status}: "
                        f"{_short_error(body)}"
                    )
                data = json.loads(body)
        except aiohttp.ClientError as exc:
            raise ConnectionError(f"Ошибка создания flow: {exc}") from exc
        flow_id = data.get("id")
        if not flow_id:
            raise AuthError("Kratos вернул flow без id.")
        return str(flow_id)

    async def _open_login_page(
        self, session: aiohttp.ClientSession, authorize_url: str
    ) -> tuple[str, str]:
        current = authorize_url
        for _ in range(10):
            try:
                async with session.get(current, allow_redirects=False) as response:
                    location = response.headers.get("Location")
                    if response.status in (301, 302, 303, 307, 308) and location:
                        next_url = urljoin(current, location)
                        if "/login" in urlparse(next_url).path:
                            current = next_url
                            continue
                        current = next_url
                        continue
                    html = await response.text()
                    if response.status != 200:
                        raise AuthError(
                            f"Страница логина: HTTP {response.status}: "
                            f"{_short_error(html)}"
                        )
                    if urlparse(str(response.url)).path.rstrip("/") != "/login":
                        raise AuthError(
                            f"Неожиданный ответ при входе: {response.url}"
                        )
                    return str(response.url), html
            except aiohttp.ClientError as exc:
                raise ConnectionError(f"Не удалось открыть страницу логина: {exc}") from exc
        raise AuthError("Слишком много редиректов при открытии логина.")

    async def _submit_login(
        self,
        session: aiohttp.ClientSession,
        login_url: str,
        form: dict[str, str],
    ) -> str | None:
        headers = {
            "Content-Type": "application/x-www-form-urlencoded",
            "Accept": "text/html,application/xhtml+xml",
            "Origin": self.settings.idp_url.rstrip("/"),
            "Referer": login_url,
        }
        try:
            async with session.post(
                login_url, data=form, headers=headers, allow_redirects=False
            ) as response:
                location = response.headers.get("Location")
                # Remix может отвечать 200 + X-Remix-Redirect.
                remix_redirect = response.headers.get("X-Remix-Redirect")
                if remix_redirect:
                    return remix_redirect
                if response.status in (301, 302, 303, 307, 308) and location:
                    return location
                body = await response.text()
                if response.status >= 400:
                    raise AuthError(
                        f"Сервер логина вернул HTTP {response.status}: "
                        f"{_short_error(body)}"
                    )
                raise AuthError(f"Вход не выполнен: {_short_error(body)}")
        except aiohttp.ClientError as exc:
            raise ConnectionError(f"Ошибка отправки логина: {exc}") from exc

    async def _resolve_code(
        self,
        session: aiohttp.ClientSession,
        location: str | None,
        headers: dict[str, str] | None = None,
    ) -> str:
        """Пройти цепочку редиректов до ``redirect_uri#code=...``."""
        redirect_uri = self.settings.redirect_uri or DEFAULT_REDIRECT_URI
        current = location
        for _ in range(15):
            if not current:
                raise AuthError("Hydra не вернула редирект с кодом.")
            code = code_from_redirect(current, redirect_uri)
            if code:
                return code
            if current.startswith(redirect_uri):
                raise AuthError("В редиректе нет параметра code.")

            try:
                async with session.get(
                    current, allow_redirects=False, headers=headers
                ) as response:
                    html = ""
                    if response.status == 200:
                        html = await response.text()
                    next_location = response.headers.get("Location")
                    if response.status in (301, 302, 303, 307, 308) and next_location:
                        current = urljoin(current, next_location)
                        continue
                    # Экран согласия Hydra.
                    if "/consent" in urlparse(str(response.url)).path:
                        current = await self._accept_consent(
                            session, str(response.url), html, headers=headers
                        )
                        continue
                    if response.status >= 400:
                        raise AuthError(
                            f"Ошибка авторизации: HTTP {response.status}: "
                            f"{_short_error(html)}"
                        )
                    raise AuthError(
                        "Вход не завершён: ожидался редирект с кодом, "
                        f"получено {response.status} {response.url}"
                    )
            except aiohttp.ClientError as exc:
                raise ConnectionError(f"Ошибка редиректа авторизации: {exc}") from exc
        raise AuthError("Слишком много редиректов при получении кода.")

    async def _accept_consent(
        self,
        session: aiohttp.ClientSession,
        url: str,
        html: str,
        headers: dict[str, str] | None = None,
    ) -> str:
        """Best-effort автосогласие Hydra (обычно клиент его пропускает)."""
        challenge = parse_qs(urlparse(url).query).get("consent_challenge", [""])[0]
        if not challenge:
            raise ConsentRequired("Hydra требует подтвердить доступ (consent).")
        form: list[tuple[str, str]] = [("consent_challenge", challenge)]
        for scope in (self.settings.scope or DEFAULT_SCOPE).split():
            form.append(("grant_scope", scope))
        form.append(("submit", "1"))
        request_headers = {
            "Content-Type": "application/x-www-form-urlencoded",
            "Referer": url,
        }
        if headers:
            request_headers.update(headers)
        try:
            async with session.post(
                url,
                data=form,
                allow_redirects=False,
                headers=request_headers,
            ) as response:
                location = response.headers.get("Location")
                if location:
                    return location
                body = await response.text()
        except aiohttp.ClientError as exc:
            raise ConsentRequired(f"Не удалось подтвердить consent: {exc}") from exc
        if "consent_challenge" in html:
            raise ConsentRequired(
                "Hydra показывает экран согласия — войдите через приложение ESTEO "
                "и сохраните refresh_token."
            )
        return url

    # ── токены ──────────────────────────────────────────────────────────────

    async def exchange_code(self, code: str, verifier: str) -> TokenSet:
        session = await self._get_session()
        form = {
            "grant_type": "authorization_code",
            "client_id": self.settings.client_id or DEFAULT_CLIENT_ID,
            "redirect_uri": self.settings.redirect_uri or DEFAULT_REDIRECT_URI,
            "code": code,
            "code_verifier": verifier,
        }
        payload = await self._post_token(session, form)
        return token_set_from_payload(payload)

    async def refresh(self, refresh_token: str) -> TokenSet:
        session = await self._get_session()
        form = {
            "grant_type": "refresh_token",
            "client_id": self.settings.client_id or DEFAULT_CLIENT_ID,
            "redirect_uri": self.settings.redirect_uri or DEFAULT_REDIRECT_URI,
            "refresh_token": refresh_token,
        }
        payload = await self._post_token(session, form, refresh_token=refresh_token)
        return token_set_from_payload(payload, fallback_refresh=refresh_token)

    async def _post_token(
        self,
        session: aiohttp.ClientSession,
        form: dict[str, str],
        *,
        refresh_token: str | None = None,
    ) -> dict[str, Any]:
        url = f"{self.settings.idp_url.rstrip('/')}{TOKEN_PATH}"
        headers = {
            "Content-Type": "application/x-www-form-urlencoded",
            "Accept": "application/json",
        }
        # APK передаёт refresh_token также в заголовке X-Token.
        if refresh_token:
            headers["X-Token"] = refresh_token
        try:
            async with session.post(url, data=form, headers=headers) as response:
                text = await response.text()
                if response.status >= 400:
                    raise AuthError(
                        f"Токен-эндпоинт: HTTP {response.status}: {_short_error(text)}"
                    )
                try:
                    payload = json.loads(text)
                except json.JSONDecodeError as exc:
                    raise AuthError(
                        f"Токен-эндпоинт вернул не JSON: {text[:200]}"
                    ) from exc
                if not isinstance(payload, dict) or not payload.get("access_token"):
                    raise AuthError(f"В ответе нет access_token: {text[:300]}")
                return payload
        except aiohttp.ClientError as exc:
            raise ConnectionError(f"Ошибка запроса токена: {exc}") from exc


def token_set_from_payload(
    payload: dict[str, Any], *, fallback_refresh: str = ""
) -> TokenSet:
    expires_in = payload.get("expires_in")
    try:
        lifetime = float(expires_in) if expires_in is not None else 0.0
    except (TypeError, ValueError):
        lifetime = 0.0
    return TokenSet(
        access_token=str(payload.get("access_token") or ""),
        refresh_token=str(payload.get("refresh_token") or fallback_refresh or ""),
        token_type=str(payload.get("token_type") or "Bearer"),
        expires_at=time.time() + lifetime if lifetime else 0.0,
        scope=str(payload.get("scope") or ""),
    )


def apply_tokens(settings: Settings, tokens: TokenSet) -> None:
    """Записать токены в настройки (без сохранения на диск)."""
    if tokens.access_token:
        settings.access_token = tokens.access_token
    if tokens.refresh_token:
        settings.refresh_token = tokens.refresh_token
    if tokens.expires_at:
        settings.expires_at = tokens.expires_at
