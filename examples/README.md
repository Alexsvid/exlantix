# Примеры для Home Assistant

Здесь лежат готовые заготовки панели и helper-ов для статистики расхода.
Перед использованием замените `exlantix_000001` на фактический префикс
сущностей вашего автомобиля.

## 1. Helper-ы

Скопируйте содержимое `configuration.yaml` в свой `configuration.yaml`
(или в package). После перезагрузки HA появятся:

* `sensor.exlantix_distance_daily` / `_weekly` — пробег за период;
* `sensor.exlantix_fuel_daily` / `_weekly` — израсходовано топлива;
* `sensor.exlantix_energy_daily` / `_weekly` — израсходовано энергии;
* `sensor.exlantix_charged_daily` / `_weekly` — заряд, добавленный в батарею;
* template-сенсоры расхода `L/100km` и `kWh/100km` за день и неделю.

`utility_meter` работает потому, что интеграция отдаёт накопительные
счётчики (`distance_total_km`, `fuel_used_total_l`, ...) с
`state_class: total_increasing`.

В каждом helper-е указан `unique_id`. Он нужен, чтобы сущность попала в
реестр HA: тогда карточки показывают значение с точностью 2 знака
(`43,60 кВт·ч`, а не `43,5999999999999 кВт·ч`), а точность можно
поменять в «Настройки → Устройства и службы → Сущности».

## 2. Как узнать свои entity_id

ID собираются из имени устройства (название автомобиля из аккаунта) и
имени сущности, поэтому у всех сущностей один и тот же префикс, а
суффикс зависит от языка HA.

1. Откройте «Инструменты разработчика → Состояния».
2. Введите в фильтр `exlantix`.
3. Посмотрите, например, на `sensor.<префикс>_battery_level` — часть
   `<префикс>` одинаковая для всех сущностей. Это и есть замена
   `exlantix_000001`.
4. Если HA работает на русском, суффиксы будут транслитерированы,
   например `sensor.exlantix_et_zariad_batarei` вместо
   `battery_level`. Таблица соответствий — ниже.

Префикс зависит от названия машины в аккаунте: это может быть
`exlantix_et`, `exlantix_000001`, `lrh000001` и т. п. Его не нужно
угадывать — он виден в любом entity_id.

### Суффиксы сущностей в русской локали

| В примере (EN) | Русская локаль |
|---|---|
| `battery_level` | `zariad_batarei` |
| `remaining_energy` | `ostatok_energii` |
| `electric_range` | `zapas_khoda_ev` |
| `fuel_range` | `zapas_khoda_na_toplive` |
| `total_range` | `obshchii_zapas_khoda` |
| `odometer` | `probeg` |
| `distance_statistics` | `probeg_statistika` |
| `fuel_used_driving` | `izraskhodovano_topliva_dvizhenie` |
| `energy_used_driving` | `izraskhodovano_energii_dvizhenie` |
| `energy_charged` | `zariazheno_energii` |
| `average_fuel_consumption` | `srednii_raskhod_topliva` |
| `average_energy_consumption` | `srednii_raskhod_elektroenergii` |
| `fuel_level` | `uroven_topliva` |
| `fuel_in_tank` | `toplivo_v_bake` |
| `charging_power` | `moshchnost_zariadki` |
| `time_to_full_charge` | `vremia_do_polnogo_zariada` |
| `cabin_temperature` | `temperatura_v_salone` |
| `outside_temperature` | `temperatura_za_bortom` |
| `12v_battery_voltage` | `napriazhenie_akb_12_v` |
| `front_left_tyre_pressure` | `davlenie_perednee_levoe` |
| `front_right_tyre_pressure` | `davlenie_perednee_pravoe` |
| `rear_left_tyre_pressure` | `davlenie_zadnee_levoe` |
| `rear_right_tyre_pressure` | `davlenie_zadnee_pravoe` |
| `online` (binary) | `na_sviazi` |
| `charging` (binary) | `idet_zariadka` |
| `charge_cable_connected` (binary) | `kabel_zariadki_podkliuchen` |
| `doors_locked` (binary) | `dveri_zakryty` |
| `engine_running` (binary) | `dvigatel_rabotaet` |
| `climate_control` (binary) | `klimat_kontrol` |
| `climate_set_temperature_left` | `zadannaia_temperatura_sleva` |
| `climate_fan_speed` | `skorost_ventiliatora` |
| `fuel_consumption_trip_computer` | `raskhod_topliva_bk` |
| `instant_fuel_consumption` | `mgnovennyi_raskhod_topliva` |
| `energy_consumption_trip_computer` | `raskhod_elektroenergii_bk` |
| `average_speed` | `sredniaia_skorost` |
| `front_left_tyre_temperature` | `temperatura_perednee_levoe_koleso` |
| `location` (device_tracker) | `mestopolozhenie` |

Проще всего один раз переименовать нужные сущности в интерфейсе HA
(«Настройки → Устройства и службы → Сущности» → сущность → шестерёнка →
Entity ID), чтобы они совпали с примером. После переименования entity_id
не меняется при смене языка.

## 3. Дашборд

1. Откройте любой дашборд → «Редактировать» → ⋮ → «Редактор конфигурации».
2. Вставьте содержимое `dashboard.yaml` (при необходимости замените
   `title` и `path`).
3. Замените все `exlantix_000001` на свой префикс, а при русской локали —
   ещё и суффиксы по таблице выше.
4. Нажмите «Сохранить».

Посмотреть актуальные ID также можно в «Настройки → Устройства и
службы → Сущности» (фильтр `exlantix`).

## 4. Климат, двигатель и бортовой компьютер

Интеграция также отдаёт поля TSP для анализа расхода:

* бинарные: `engine_on`, `climate_on`, `climate_auto`,
  `rear_climate_auto`, `climate_dual_zone`, `air_purification`,
  `steering_wheel_heating`, `windshield_heating`, `front_defrost`,
  `rear_defrost`, `side_mirror_heating`;
* уровни обогрева/вентиляции (0–3): `seat_heat_*`, `seat_vent_*`,
  `steering_wheel_heat_level`, `side_mirror_heating_level`;
* климат: `climate_mode`, `climate_fan_speed`,
  `climate_set_temp_left_c`, `climate_set_temp_right_c`,
  `climate_airflow_mode`, `air_quality`;
* батарея: `battery_heating_status`, `battery_preheating_status`,
  `rapid_heating_status`, `rapid_cooling_status`;
* бортовой компьютер: `average_speed_kmh`,
  `average_fuel_l_per_100km`, `instant_fuel_consumption_l_per_100km`,
  `average_energy_wh_km`.

Сырые режимы и статусы прогрева батареи оставлены числами без единиц: их
точные диапазоны в TSP не документированы. Для накопления статистики по
ним в HA достаточно включить эти сущности в `recorder`/долгосрочную
статистику и сопоставлять с температурой за бортом.

## 5. Что показывают счётчики

* `distance_total_km` — сумма приростов одометра с момента первого опроса.
* `fuel_used_total_l` — оценка израсходованного топлива по падению уровня
  в баке. Нужен объём бака в настройках интеграции.
* `energy_used_total_kwh` — оценка энергии, отданной тяговой батареей.
  Нужна ёмкость батареи.
* `energy_charged_total_kwh` — оценка энергии, добавленной в батарею во
  время зарядки.
* `fuel_l_per_100km` / `energy_kwh_per_100km` — средний расход за всё
  время наблюдения (не за поездку).

Статистика копится с момента установки/обновления интеграции и
сохраняется между перезапусками HA. После изменения ёмкости батареи или
объёма бака старые накопленные значения не пересчитываются.

## 6. Точность

Уровень топлива и SOC приходят с шагом около 1 %, а опрос по умолчанию
идёт раз в 5 минут. На коротких поездках расход будет шумным; на
дневном/недельном интервале — заметно стабильнее. Для гибрида смотрите
топливный и электрический расход отдельно: «общий» расход зависит от
того, как часто вы заряжаете батарею.

## Опционально: ApexCharts

Если установлена HACS-карточка `apexcharts-card`, в конец дашборда можно
добавить более наглядные столбики по дням:

```yaml
type: custom:apexcharts-card
header:
  show: true
  title: Расход топлива по дням
graph_span: 7d
span:
  end: day
series:
  - entity: sensor.exlantix_fuel_consumption_daily
    type: column
    name: L/100km
```

Для электроэнергии сделайте вторую такую же карточку с
`sensor.exlantix_energy_consumption_daily` (единицы разные, поэтому
лучше не смешивать их в одном графике).
