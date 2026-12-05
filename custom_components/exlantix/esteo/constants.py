"""Константы облака ESTEO (Exlantix ET, Россия).

Источник: APK ``com.kodix.onives.esteo`` 1.2.9 (React Native + Chery IOV SDK).

Схема доступа к данным:

* BFF ESTEO (``backend.prod.esteo.ru``) — аккаунт, список автомобилей,
  телематический токен Chery (``POST /telematics/v1/chery/account/login``).
* Chery TSP (``tspconsole.chery.ru``) — real-time состояние автомобиля.
  Запросы подписываются HMAC-SHA256 тем же ключом, что и в приложении.
"""

from __future__ import annotations

APP_NAME = "exlantix"
VERSION = "0.3.0"

# ── Хосты ─────────────────────────────────────────────────────────────────────
DEFAULT_BASE_URL = "https://backend.prod.esteo.ru"
DEFAULT_IDP_URL = "https://idp.prod.esteo.ru"

# ── OAuth2 / Hydra (публичный клиент, Authorization Code + PKCE) ─────────────
DEFAULT_CLIENT_ID = "43962376-cd37-48e3-8df9-c28077e5fc17"
DEFAULT_AUDIENCE = "com.kodix.onives.esteo"
DEFAULT_REDIRECT_URI = "https://app.omoda.dev/auth"
DEFAULT_SCOPE = "offline_access openid"
DEFAULT_BRAND = "esteo"
AUTHORIZE_PATH = "/oauth2/auth"
TOKEN_PATH = "/oauth2/token"
LOGIN_PATH = "/login"

#: Нативный вход, которым пользуется мобильное приложение.
NATIVE_LOGIN_PATH = "/api/login"
NATIVE_FLOW_PATH = "/self-service/login/api"
NATIVE_LOGIN_HEADERS = {"x-brand": "esteo", "x-platform": "android"}
#: Политики, которые приложение принимает при входе.
NATIVE_ACCEPTED_POLICIES = ("privacy", "mobile_license", "mobile")

#: Канал Chery IOV, который использует приложение ESTEO.
DEFAULT_CHANNEL_ID = 10

DEFAULT_USER_AGENT = "ESTEO/1.2.9 (Android 14; arm64-v8a)"

# ── Пути BFF (подтверждены в Hermes-бандле APK) ──────────────────────────────
API_ACCOUNT = "/telematics/v1/chery/account"
API_ACCOUNT_LOGIN = "/telematics/v1/chery/account/login"
API_ACCOUNT_LOGOUT = "/telematics/v1/chery/account/logout"
API_ACCOUNT_CONFIG = "/telematics/v1/chery/account/config"
API_ACCOUNT_LANGUAGE = "/telematics/v1/chery/account/language"

API_VEHICLES = "/telematics/v1/chery/vehicle"
API_VEHICLE_AUTHORITY = "/telematics/v1/chery/vehicle/authority"
API_VEHICLE_SIM = "/telematics/v1/chery/vehicle/sim-state"
API_VEHICLE_CHECK_PASSWORD = "/telematics/v1/chery/vehicle/check-password"
API_VEHICLE_TASK = "/telematics/v1/chery/vehicle/task"
API_VEHICLE_EVENTS = "/telematics/v1/chery/vehicle/event-tracking"
API_REMOTE_ITEMS = "/telematics/v1/chery/vehicle/remote-control/items"
API_ELECTRONIC_FENCE = "/telematics/v1/chery/electronic-fence"

#: Профиль и автомобили в терминах BFF (не TSP).
API_USER_CARS = "/users/v1/cars"
API_PROFILE = "/users/v1/profile"

# ── Chery RU TSP ─────────────────────────────────────────────────────────────
TSP_URL = "https://tspconsole.chery.ru"
TSP_REALTIME_PATH = "/asr/manager/realtime"
TSP_TENANT_ID = "ru-1"
#: ``APP_ID`` из EnvDataSource[4] (RU prod). Исторически совпадает с tenant id.
TSP_APP_ID = "ru-1"
TSP_APP_SECRET = "RQUIP7rCoYd83Hd7792TbX498M4U094Ma9fA4D445A03a7665302"
#: tagEncrypt из EnvDataSource[4]: 1 — подпись без nonce, 2 — с nonce.
TSP_TAG_ENCRYPT = "1"
TSP_MQTT_HOST = "tspemqx-app.chery.ru"
TSP_MQTT_PORT = 8083

REQUEST_TIMEOUT = 30
