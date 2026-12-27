# ESTEO: результаты разбора APK и живых проверок

Актуально для `com.kodix.onives.esteo` 1.2.9 (code 2723), XAPK
`apk/com.kodix.onives.esteo-2723_arm64-v8a.xapk`.

## Приложение

- React Native (Hermes) + `react-native-chery-telematics` (Nitro) поверх
  Chery IOV SDK.
- Бренд-обёртка: ничего не считает сама, телеметрия приходит из Chery TSP
  через BFF ESTEO.
- `BuildConfig`:

```text
REACT_API_URL=https://backend.prod.esteo.ru
REACT_HYDRA_URL=https://idp.prod.esteo.ru
REACT_HYDRA_CLIENT_ID=43962376-cd37-48e3-8df9-c28077e5fc17
REACT_HYDRA_AUDIENCE=com.kodix.onives.esteo
REACT_AUTH_REDIRECT_URL=https://app.omoda.dev/auth
REACT_IOV_SDK_ENV=4
REACT_TELEMATICS_CHANNEL_ID=10
REACT_BRAND=esteo
```

## Авторизация

OAuth2 Authorization Code + PKCE (S256), клиент публичный (без secret).

### Основной путь (как в приложении)

1. `GET https://idp.prod.esteo.ru/oauth2/auth`
   - `client_id`, `response_type=code`, `scope=offline_access openid`,
     `redirect_uri=https://app.omoda.dev/auth`, `state` (≥ 8 символов),
     `code_challenge`, `code_challenge_method=S256`, `response_mode=fragment`,
     `access_type=offline`, `audience`, `brand=esteo`.
   - → `302 /login?login_challenge=...`.
2. `GET https://idp.prod.esteo.ru/self-service/login/api`
   (`Accept: application/json`) → нативный flow Kratos, `id` = `flowId`.
3. `POST https://idp.prod.esteo.ru/api/login`
   (`x-brand: esteo`, `x-platform: android`) с телом:

   ```json
   {
     "loginChallengeId": "<login_challenge>",
     "flowId": "<flowId>",
     "phone": "+7 (999) 123-45-67",
     "password": "...",
     "acceptedPolicies": ["privacy", "mobile_license", "mobile"]
   }
   ```

   Сервер сам находит пользователя по телефону и подставляет его настоящий
   Kratos-идентификатор. Успех → `{"url": "...", "sessionToken": "..."}`.
4. `GET` по `url` (Hydra с `login_verifier`) **с заголовком
   `xSessionToken: <sessionToken>`** → цепочка `302` до
   `https://app.omoda.dev/auth#code=...`. Без этого заголовка consent-страница
   не видит сессию Kratos и редиректит обратно на `/login`.
5. `POST https://idp.prod.esteo.ru/oauth2/token`
   `grant_type=authorization_code`, `client_id`, `redirect_uri`, `code`,
   `code_verifier` → `access_token`, `refresh_token`, `expires_in`.

### Резервный путь (веб-форма Remix)

1. Страница логина — Remix. CSRF-токен лежит в
   `window.__remixContext.state.loaderData["routes/login/index"].token`.
2. `POST` на текущий `/login?...&flow=...&iss_at=...` с
   `application/x-www-form-urlencoded`:
   `phone`, `password`, `csrf_token`. Remix проксирует ввод в Kratos
   (`/self-service/login?flow=...`, узлы `identifier`, `password`,
   `method=password`).
   - Remix передаёт `phone` в Kratos **без нормализации**, как `identifier`.
     Поэтому этот путь работает только если Kratos-идентификатор совпадает
     с телефоном. У аккаунтов, созданных дилером, идентификатор может быть
     другим — тогда нужен нативный `/api/login`.
   - IDP хранит телефон в «красивом» формате `+7 (999) 123-45-67`
     (так его отдаёт `/api/recover`), поэтому компактный `+79991234567`
     не подходит. CLI приводит номер к этому виду автоматически.
3. Неверный пароль → HTTP 200 и код Kratos `4000006` в HTML.

Обновление:

```text
POST /oauth2/token
Content-Type: application/x-www-form-urlencoded
X-Token: <refresh_token>

grant_type=refresh_token&client_id=...&redirect_uri=...&refresh_token=...
```

Админка Hydra закрыта (404).

## BFF

Все пути требуют `Authorization: Bearer <access_token>`. Без токена — `401`.

| Метод | Путь | Назначение |
| --- | --- | --- |
| GET | `/telematics/v1/chery/vehicle` | список авто + состояние |
| GET | `/telematics/v1/chery/vehicle/authority?vin=` | права |
| GET | `/telematics/v1/chery/vehicle/sim-state?vin=` | SIM/связь |
| GET | `/telematics/v1/chery/vehicle/remote-control/items?vin=` | доступные команды |
| GET | `/telematics/v1/chery/vehicle/task?vin=` | задачи команд |
| GET | `/telematics/v1/chery/vehicle/event-tracking?vin=` | события |
| POST | `/telematics/v1/chery/account/login` | логин телематики, тело `loginDto` |
| GET | `/telematics/v1/chery/account` | телематический аккаунт |
| GET/POST | `/telematics/v1/chery/electronic-fence...` | геозоны |

`/telematics/v1/support/problem-reasons` и `problem-report` — поддержка.
`/users/v1/cars` — автомобили в профиле BFF (модель, имя).

Формат ошибок: `{"status":401,"message":"Unauthorized"}`.

## Телеметрия

Состояние приходит **напрямую из Chery TSP**: `POST
https://tspconsole.chery.ru/asr/manager/realtime` (BFF такого пути не имеет).
Ответ — `body` с полями `CVVehicleState` (все значения — строки). Основные поля:

| Поле | Смысл |
| --- | --- |
| `vin` | VIN |
| `onlineStatus` | `"1"` — на связи |
| `doorLock` | `"1"` — **разблокировано** |
| `frontLeftDoor`, `frontRightDoor`, `backLeftDoor`, `backRightDoor` | `"1"` — открыто |
| `frontLeftWindowState` и др. | `0` закрыто, `1` вентиляция, `3` открыто |
| `trunkDoor`, `hood` | `"1"` — открыто |
| `chargeState` | `0` нет, `1` заряжается, `2` завершено |
| `chargeGunState` | `"1"` — кабель подключён |
| `chargingPower` | кВт |
| `remainChargeTime` | минуты |
| `dumpEnergy` | SOC, **проценты** (проверено на живом авто) |
| `pureElectricRange` | запас хода на электро (WLTC/паспорт), км |
| `dynamicPureElectricRange` | динамический запас хода на электро, км |
| `mileageSurplus` | **запас хода на топливе**, км |
| `dynamicCombinedRange` | общий запас хода (топливо + электро), км |
| `wltcPureElectricRange`, `wltcMileageSurplus`, `wltcCombinedRange` | те же величины по WLTC |
| `odometer` | пробег, км |
| `vehicleSpeed` | км/ч |
| `inCarTemperature` | температура в салоне |
| `lat`, `lon` | координаты |
| `lFrontTyre`, `rFrontTyre`, `lRearTyre`, `rRearTyre` | давление |
| `lFrontTyreTemp`, `rFrontTyreTemp`, `lRearTyreTemp`, `rRearTyreTemp` | температура шин |
| `tirePressureUnit` | единица давления |
| `engineState` | `"1"` — ДВС запущен |
| `frontHVACState` | `"1"` — климат-контроль включён |
| `frontHvacMode`, `frontHVACSpeed`, `ventsMode` | режим, скорость вентилятора и режим обдува (сырые значения) |
| `frontAutoState`, `backAutoState`, `hvacDualMode` | авторежим переда/зада и двухзонный климат (0/1) |
| `frontSetTempLeft`, `frontSetTempRight` | заданная температура, °C |
| `airQuality`, `airPurification` | качество воздуха (0 — свежий, 1–5 — уровни) и очистка (0/1) |
| `dSeatHeatingState`, `pSeatHeatingState`, `l/m/rSeatHeatingState2` | обогрев сидений, уровень 0–3 |
| `dSeatVentilateState`, `pSeatVentilateState`, `l/m/rSeatVentilateState2` | вентиляция сидений, уровень 0–3 |
| `steerWheelHeating`, `steerWheelHeatLevel` | обогрев руля (0/1) и его уровень |
| `frontWindshieldHeat` | обогрев лобового стекла (0/1) |
| `fWinHeatingState`, `rWinHeatingState` | обдув/обогрев переднего и заднего стекла (0/1) |
| `sideMirrorHeatSwitch` | обогрев боковых зеркал, уровень 0–3 |
| `batteryHeatingSts`, `batteryPreheatingStatus`, `rapidHeatSts`, `rapidColdSts` | статусы прогрева/охлаждения батареи (сырые значения) |
| `averageSpeed` | средняя скорость, км/ч |
| `averageFuel`, `averageFuelUnit`, `averageFuelKml`, `averageFuelMpg` | средний расход топлива и его варианты |
| `insFuelConsum`, `insFuelConsumUnit` | мгновенный расход топлива |
| `avgHkPowerWhkm`, `avgHkPowerWh50km`, `avgHkPowerKwh50km` | средний расход электроэнергии |

`dumpEnergy` — это SOC в процентах (в приложении выводится с «%»). Если
задана `battery_capacity_kwh`, остаток энергии считается как
`dumpEnergy / 100 * ёмкость`. `odometer` — км, `odometerMile` — мили.

Семантика булевых полей и уровней взята из Chery IOV SDK:
`DtoConvertersKt.isEnabled()` считает включённым только `"1"`, а
`ExtensionsKt.toClimateLevelEnum()` переводит `0–3` в
`OFF/LOW/COMMON/HIGH`. Поэтому обогрев/вентиляция сидений, обогрев зеркал и
уровень обогрева руля отдаются числовыми уровнями, а не бинарными
сенсорами. Для `sideMirrorHeatSwitch` это особенно важно: несмотря на имя
поля, SDK трактует его как уровень 0–3.

Важно: `mileageSurplus` — это **не** общий запас, а запас хода на топливе
(в SDK поле называется `remainingFuelRange`). Общий запас —
`dynamicCombinedRange` (в проверке: 72 + 621 = 693 км).

## Chery TSP (проверено)

`EnvDataSource` (строка 4, РФ):

```text
TSP:        https://tspconsole.chery.ru
MQTT:       tspemqx-app.chery.ru:8083
tenant:     ru-1
APP_SECRET: RQUIP7rCoYd83Hd7792TbX498M4U094Ma9fA4D445A03a7665302
tagEncrypt: 1
tagSSL:     0
```

Подпись tag 1 (`h/ldkb.java`) — **HMAC-SHA256**:

```text
key  = even_chars(APP_SECRET)          # индексы 0, 2, 4, …
data = sorted "key=value&..."          # включает appId
     + "secretKey=" + key + "&timestamp=" + ms
sign = HMAC-SHA256(key, data).hex().upper()
```

Для tag 2 в данные добавляется `&nonce=<nonce>` **перед** `&timestamp=`
(точнее: `secretKey=…&nonce=…&timestamp=…`), а `nonce` (18 цифр) идёт
отдельным заголовком. В РФ `tagEncrypt=1`, поэтому nonce не используется;
сервер принимает обе схемы, клиент при ошибке подписи повторяет запрос
с tag 2.

Заголовки: `Authorization: <userToken>`, `timestamp` (мс),
`x-TenantId` (в SDK — пустая строка, если tenant не задан),
`Content-Type: application/json`. `appId` в теле — `ru-1`.

Токен `userToken` берётся из BFF:
`POST /telematics/v1/chery/account/login` с телом `{"token": <access_token>}`
→ `{"code":"000000","body":{"userToken":"…","expireDate":"…"}}`.

MQTT клиент: `app_<channelId>_<accountId>`, топик
`app/<channelId>/<accountId>/account/msgCenter/msg`, пароль — MD5 от
`accountId + "fa89db3abe8045919d70c6ed3cc65bc5"` (требует проверки).

## Что осталось проверить

- Прямой MQTT к Chery TSP и формат push-сообщений.
- GPS-координаты в ответе realtime отсутствуют; нужен отдельный endpoint
  или push-сообщение.
- Полный набор полей для remote control (команды пока не реализованы).
- Обновление `userToken` за месяц до истечения реализовано; проверить
  фактическую реакцию TSP на просроченный токен.

