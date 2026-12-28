# Exlantix ET — мониторинг через облако ESTEO

Standalone-приложение на Python для чтения телеметрии Exlantix ET из облака
официального приложения **ESTEO** (`com.kodix.onives.esteo`). Работает без
Home Assistant: CLI, опрос по расписанию, JSON/таблица, публикация в MQTT
(включая HA discovery). В репозитории также есть нативная интеграция
Home Assistant — см. раздел «Home Assistant».

Интеграция неофициальная. Используйте только со своим аккаунтом и своим
автомобилем.

## Что уже работает

- Вход в ESTEO по телефону и паролю (нативный `POST /api/login`, OAuth2
  Authorization Code + PKCE, Ory Hydra / Kratos).
- Обновление токена по `refresh_token`.
- Список автомобилей: `GET /telematics/v1/chery/vehicle`.
- Телематический токен Chery: `POST /telematics/v1/chery/account/login`.
- **Real-time состояние** напрямую из Chery TSP
  (`POST tspconsole.chery.ru/asr/manager/realtime`) с HMAC-подписью.
- Нормализация телеметрии Chery IOV: заряд, остаток энергии, пробег,
  запас хода, двери/окна/замок, шины и их температура, координаты,
  зарядка, двигатель, климат, обогрев/вентиляция и показатели бортового
  компьютера (средняя скорость и расход).
- Накопительная статистика: пробег, израсходованное топливо и энергия,
  заряженная энергия, средний расход на 100 км.
- Опрос в цикле, NDJSON для интеграций и MQTT с HA discovery.

Схема проверена на живом аккаунте и автомобиле Exlantix ET (декабрь 2026):
TSP возвращает 90+ полей состояния.

## Установка

```bash
cd Exlantix
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[mqtt,pretty]"
```

Минимально достаточно `pip install -e .` — нужен только `aiohttp`.
`paho-mqtt` — для публикации в MQTT, `rich` — для красивой таблицы.

## Вход

```bash
exlantix auth login --phone +79991234567
```

Номер можно вводить в любом виде (`+79991234567`, `89991234567`,
`+7 (999) 123-45-67`) — CLI сам приводит его к формату приложения
`+7 (999) 123-45-67`.

По умолчанию используется тот же путь, что и в мобильном приложении:
`POST https://idp.prod.esteo.ru/api/login` (сервер сам находит пользователя
по телефону). Если он недоступен, есть резервный вход через HTML-форму:

```bash
exlantix auth login --phone +79991234567 --web
```

Пароль запрашивается скрыто и **не сохраняется**. В
`~/.config/exlantix/config.json` (права `0600`) остаются только токены:
`access_token`, `refresh_token`, телематический `telematics_token` и сроки
действия.

Если вход уже выполнен в приложении и есть `refresh_token`, можно сохранить
токены вручную:

```bash
exlantix auth token --access <access_token> --refresh <refresh_token>
```

## Команды

```bash
exlantix vehicles                 # список авто
exlantix status                   # текущий статус (таблица)
exlantix status --json            # JSON
exlantix status --raw             # сырой ответ Chery TSP
exlantix watch --interval 60      # обновлять экран
exlantix watch --json --count 10  # 10 строк NDJSON
exlantix mqtt                     # публиковать в MQTT
exlantix doctor                   # диагностика (включая TSP real-time)
exlantix account                  # телематический аккаунт ESTEO
exlantix account login            # получить токен TSP (POST /account/login)
exlantix auth refresh             # обновить access token
exlantix auth logout              # удалить токены
exlantix raw GET /telematics/v1/chery/vehicle
```

Полезные сырые запросы для исследования:

```bash
exlantix raw GET /telematics/v1/chery/vehicle
exlantix raw GET /telematics/v1/chery/vehicle/sim-state --param vin=<VIN>
exlantix raw GET /telematics/v1/chery/vehicle/remote-control/items --param vin=<VIN>
exlantix raw GET /telematics/v1/chery/vehicle/authority --param vin=<VIN>
```

## Безопасная диагностика

Чтобы показать структуру ответов, не раскрывая секреты, запустите:

```bash
tools/collect.sh
```

Скрипт выполняет `doctor`, `/telematics/v1/chery/account`,
`/telematics/v1/chery/vehicle`, `/users/v1/cars` и `/users/v1/profile`,
а результат складывает в `captures/safe/` уже обезличенным: токены, VIN,
телефон, координаты, `tUserId`/`accountId` и подписи заменяются на
`<redacted:...>`. Сырые ответы на диск не пишутся.

## Настройки

Файл: `~/.config/exlantix/config.json` (или `EXLANTIX_CONFIG`).
Посмотреть и изменить:

```bash
exlantix config show
exlantix config set scan_interval 120
exlantix config set battery_capacity_kwh 82
```

| Ключ | Назначение |
| --- | --- |
| `base_url` | BFF ESTEO, по умолчанию `https://backend.prod.esteo.ru` |
| `idp_url` | OAuth-сервер, `https://idp.prod.esteo.ru` |
| `client_id`, `audience`, `redirect_uri`, `scope`, `brand` | параметры OAuth |
| `access_token`, `refresh_token`, `expires_at` | сессия ESTEO |
| `account_id`, `telematics_token`, `telematics_expires_at` | телематический аккаунт Chery |
| `tsp_base_url`, `tsp_app_id`, `tsp_app_secret`, `tsp_tag_encrypt`, `tenant_id` | прямой доступ к TSP |
| `vin` | выбранный автомобиль |
| `battery_capacity_kwh` | ёмкость батареи для расчёта остатка энергии |
| `scan_interval` | интервал опроса, секунды |
| `mqtt_*` | брокер, топик, HA discovery |

### Процент заряда

Chery TSP отдаёт `dumpEnergy` — это **SOC в процентах** (в приложении
показывается с единицей «%»). Если задана `battery_capacity_kwh`, остаток
энергии дополнительно считается как `dumpEnergy / 100 * ёмкость`. Поле `soc`,
если оно появится, имеет приоритет.

## MQTT

```bash
exlantix config set mqtt_host 192.168.1.10
exlantix config set mqtt_port 1883
exlantix config set mqtt_username mqtt
exlantix config set mqtt_password secret
exlantix config set mqtt_base_topic exlantix
exlantix config set mqtt_discovery true
exlantix mqtt
```

Состояние: `exlantix/<VIN>/state` (JSON, retain). При
`mqtt_discovery=true` публикуются конфиги для Home Assistant:
`sensor`, `binary_sensor`, `device_tracker`.

## Home Assistant

В репозитории есть нативная интеграция `custom_components/exlantix`
(домен `exlantix`). Она не требует standalone-приложения и не использует
MQTT: координатор сам опрашивает ESTEO и Chery TSP.

### Установка

**HACS (как custom repository):**

1. HACS → Integrations → ⋮ → Custom repositories.
2. Добавьте `https://github.com/Alexsvid/exlantix`, категория **Integration**.
3. Установите «EXLANTIX ET (ESTEO)» и перезапустите Home Assistant.

**Вручную:** скопируйте каталог `custom_components/exlantix` в
`<config>/custom_components/exlantix` и перезапустите Home Assistant.

### Настройка

Настройки → Устройства и службы → Добавить интеграцию → **EXLANTIX ET
(ESTEO)**.

1. Введите телефон и пароль от приложения ESTEO (пароль не сохраняется,
   остаются только токены).
2. Если в аккаунте несколько автомобилей — выберите нужный.
3. Откройте «Настроить» у добавленной записи, чтобы задать интервал опроса
   (по умолчанию 5 минут), ёмкость тяговой батареи и объём топливного бака.
   Ёмкости нужны для остатка энергии, литров в баке и расчёта расхода
   (необязательно, можно оставить 0).

Интеграция создаёт устройство с сенсорами:

- заряд ВВ-батареи, остаток энергии, запас хода (EV / топливо / общий);
- пробег, скорость, мощность и время зарядки;
- температура в салоне, уровень и объём топлива, напряжение АКБ 12 В;
  TSP/SDK не отдаёт температуру за бортом, поэтому соответствующий
  сенсор может оставаться в состоянии `unknown`;
- давление и температура в четырёх шинах;
- накопительные счётчики и расход: пробег, израсходовано топлива/энергии,
  заряжено энергии, `л/100 км` и `кВт·ч/100 км`;
- климат и обогрев: режим и скорость вентилятора, заданные температуры
  слева/справа, режим обдува, качество воздуха, уровни обогрева и
  вентиляции сидений (0–3), уровень обогрева руля и боковых зеркал,
  статусы прогрева/охлаждения батареи;
- бортовой компьютер: средняя скорость, средний и мгновенный расход
  топлива (`л/100 км`) и средний расход электроэнергии (`Wh/км`).

Бинарные сенсоры: зарядка, кабель, замок, двери, окна, багажник, капот,
наличие связи, работа двигателя, климат-контроль, авторежим и двухзонный
климат, очистка воздуха, обогрев руля/лобового стекла/зеркал, обдув
переднего и заднего стекла. Плюс `device_tracker` с координатами
автомобиля на карте.

Значения уровней обогрева/вентиляции сидений, руля и зеркал отдаются
числом `0–3` (`0` — выключено, `1` — низкий, `2` — средний, `3` —
высокий), как в SDK Chery IOV. Сырые режимы климата и статусы
прогрева/охлаждения батареи тоже выведены числами без единиц: их точные
диапазоны в TSP не документированы.

При истечении сессии Home Assistant сам предложит повторно войти
(reauth). Токены обновляются автоматически.

### Статистика расхода и дашборд

TSP отдаёт только мгновенные значения, поэтому расход считается по
приростам между опросами:

- падение уровня топлива × объём бака → израсходованные литры;
- падение SOC × ёмкость батареи → израсходованные кВт·ч;
- рост SOC во время зарядки → заряженные кВт·ч;
- сумма положительных приростов одометра → пробег.

Счётчики сохраняются в HA Store и переживают перезапуск. Расход на
100 км показывается после первых 10 км наблюдения. Статистика копится с
момента первого опроса; при изменении ёмкости батареи или бака старые
значения не пересчитываются.

Для разбивки по дням и неделям используйте `utility_meter` и
template-сенсоры из [`examples/configuration.yaml`](examples/configuration.yaml),
а готовую панель возьмите в [`examples/dashboard.yaml`](examples/dashboard.yaml).
Инструкция и оговорки о точности — в [`examples/README.md`](examples/README.md).

### Внешний коллектор

Для долгосрочного анализа расхода на отдельной машине (например, Windows
HTPC) есть модуль `collector/`: он забирает историю HA в локальную SQLite
базу, выделяет поездки и строит отчёты по дням и температуре. Инструкция —
в [`docs/collector.md`](docs/collector.md).

### Структура компонента

```text
custom_components/exlantix/
  __init__.py       настройка записи, runtime data
  config_flow.py    вход, выбор авто, reauth, options flow
  coordinator.py    опрос TSP, нормализация и накопительная статистика
  entity.py         общая база сущностей
  sensor.py         сенсоры, включая расход и счётчики
  binary_sensor.py  бинарные сенсоры
  device_tracker.py координаты автомобиля
  const.py          константы интеграции
  estoe/            вендоренный клиент ESTEO/TSP, включая stats.py
  translations/     en.json, ru.json
```

Клиент в `estoe/` синхронизируется из пакета `exlantix`:

```bash
python tools/sync_ha_vendor.py
```


## Переменные окружения

`EXLANTIX_CONFIG`, `EXLANTIX_ACCESS_TOKEN`, `EXLANTIX_REFRESH_TOKEN`,
`EXLANTIX_VIN`, `EXLANTIX_BATTERY_CAPACITY_KWH`, `EXLANTIX_MQTT_HOST` и т. п.
Удобно для cron/systemd, чтобы не читать конфиг с диска.

## Как это устроено

```text
exlantix auth login
  └─ POST idp.prod.esteo.ru/api/login        (phone, password)
     └─ {url, sessionToken}
        └─ GET url с заголовком xSessionToken → Hydra consent → code
           └─ POST /oauth2/token (code + PKCE verifier) → access/refresh

exlantix status
  ├─ GET  backend.prod.esteo.ru/telematics/v1/chery/vehicle
  │   └─ Bearer access_token → метаданные авто и VIN
  ├─ POST backend.prod.esteo.ru/telematics/v1/chery/account/login
  │   └─ {token: access_token} → {userToken, expireDate}
  └─ POST tspconsole.chery.ru/asr/manager/realtime
      ├─ Authorization: <userToken>, timestamp, x-TenantId
      ├─ body {vin, appId, sign}
      └─ sign = HMAC-SHA256(secret, sorted params + timestamp)
```

BFF ESTEO **не отдаёт** real-time состояние: приложение ESTEO инициализирует
нативный Chery IOV SDK и ходит в TSP напрямую. Подпись TSP восстановлена из
`CVNetManager` (`h/ldkb.java`): ключ — чётные символы `APP_SECRET`, данные —
отсортированные `key=value&`, затем `secretKey=…&timestamp=…`. Для РФ
используется tag 1 (без `nonce`); tag 2 с `nonce` поддерживается как резерв.

Телематический токен живёт долго (около года) и обновляется автоматически,
когда до истечения остаётся меньше месяца.

## Проверка

Быстрая проверка без реального входа:

```bash
exlantix doctor
exlantix auth login --phone +70000000000   # ожидаемо: «Неверный телефон или пароль»
```

Полная проверка на своём аккаунте:

```bash
exlantix auth login --phone +7...
exlantix vehicles
exlantix status --raw
exlantix status
```

Если `vehicles` вернул пусто или `401`:

1. `exlantix doctor` — проверить срок токена.
2. `exlantix auth refresh`.
3. Если при входе появляется экран согласия Hydra — завершите вход в
   приложении ESTEO и сохраните `refresh_token` через `auth token`.
4. Пришлите сырой ответ `status --raw` — по нему уточняются имена полей.

## Ограничения

- Только чтение. Команды удалённого управления не реализованы.
- Пароль не хранится; при истечении `refresh_token` нужен повторный вход.
- Имена полей у разных прошивок могут отличаться — нормализатор ищет
  известные варианты, а `status --raw` показывает исходный JSON.
- Автоматизация может нарушать пользовательское соглашение приложения.

## Разработка

```bash
.venv/bin/python -m pytest -q          # клиент и статические проверки компонента
```

Тесты HA-интеграции требуют установленного Home Assistant:

```bash
python3 -m venv .venv-ha
.venv-ha/bin/pip install homeassistant pytest-homeassistant-custom-component
.venv-ha/bin/pytest ha_tests -q
```

Структура:

```text
exlantix/
  auth.py       OAuth2 + PKCE, нативный /api/login, разбор Remix-логина
  api.py        клиент BFF, refresh, телематический токен
  tsp.py        прямой клиент Chery TSP (HMAC-подпись, realtime)
  telemetry.py  нормализация CVVehicleState → Telemetry
  stats.py      накопительные счётчики и расход
  config.py     настройки и токены
  cli.py        команды
  output.py     таблица/JSON
  mqtt.py       MQTT + HA discovery
examples/
  configuration.yaml  utility_meter и шаблоны расхода
  dashboard.yaml      готовая панель
docs/
  estoe.md      результаты реверса APK и живых проверок
```

`custom_components/exlantix/` — нативная интеграция Home Assistant (см. выше).
`ha_tests/` — тесты компонента на pytest-homeassistant-custom-component.
