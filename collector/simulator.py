"""Синтетический сценарий коротких поездок с 5-минутным опросом.

Сценарий воспроизводит типичный день Exlantix ET: несколько поездок по
4–5 км, стоянки между ними, одна короткая остановка внутри поездки,
предпрогрев салона перед первой поездкой и ночная зарядка. Значения
SOC/топлива квантуются до 1 %, как у реального TSP.

Модуль не обращается к сети и не использует HA — только генерирует
``Snapshot`` для проверки сегментации и аналитики.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, datetime, timedelta

from .models import Snapshot

STEP_SECONDS = 300
TICKS_PER_DAY = 24 * 60 // 5

#: (минута от полуночи, скорости км/ч по 5-минутным интервалам, ДВС).
#: Нулевая скорость внутри третьей поездки — короткая остановка < 10 минут.
DAY_PLANS: tuple[tuple[int, tuple[float, ...], bool], ...] = (
    (7 * 60 + 30, (15.0, 20.0, 19.0), False),
    (9 * 60 + 10, (16.0, 22.0, 20.0), True),
    (12 * 60 + 40, (15.0, 0.0, 20.0, 19.0), False),
    (18 * 60 + 20, (18.0, 24.0, 18.0), True),
)
PRECONDITION_TICKS_BEFORE_FIRST_TRIP = 4
NIGHT_CHARGE_START_MINUTE = 23 * 60
NIGHT_CHARGE_TARGET_PERCENT = 90.0
NIGHT_CHARGE_KWH_PER_TICK = 0.8


@dataclass(frozen=True)
class SimulatedTrip:
    start_ts: float
    end_ts: float
    distance_km: float
    engine_on: bool


@dataclass(frozen=True)
class SimulationResult:
    snapshots: tuple[Snapshot, ...]
    expected_trips: tuple[SimulatedTrip, ...]
    outside_temp_c: float


@dataclass(frozen=True)
class _Activity:
    speed_kmh: float = 0.0
    engine_on: bool = False
    climate_on: bool = False
    charging: bool = False


def _quantize_percent(value: float) -> float:
    return float(round(max(0.0, min(100.0, value))))


def _plan_ticks(
    outside_temp_c: float,
) -> dict[int, _Activity]:
    activities: dict[int, _Activity] = {}
    climate_default = outside_temp_c < 18.0 or outside_temp_c > 28.0

    for trip_index, (start_minute, speeds, engine_on_plan) in enumerate(DAY_PLANS):
        start_tick = start_minute // 5
        for offset, speed in enumerate(speeds):
            activities[start_tick + offset] = _Activity(
                speed_kmh=speed,
                engine_on=bool(engine_on_plan and outside_temp_c < 5.0 and speed > 0.0),
                climate_on=climate_default,
            )

    # Предпрогрев салона перед первой поездкой: климат работает на стоянке.
    first_tick = DAY_PLANS[0][0] // 5
    for offset in range(1, PRECONDITION_TICKS_BEFORE_FIRST_TRIP + 1):
        tick = first_tick - offset
        if tick >= 0:
            activities[tick] = _Activity(
                speed_kmh=0.0,
                engine_on=False,
                climate_on=climate_default,
            )
    return activities


def simulate_short_trips(
    *,
    days: int = 1,
    start: datetime | None = None,
    outside_temp_c: float = -5.0,
    battery_capacity_kwh: float = 40.0,
    fuel_tank_capacity_l: float = 67.0,
    initial_battery_percent: float = 80.0,
    initial_fuel_percent: float = 60.0,
    odometer_km: float = 10_000.0,
) -> SimulationResult:
    """Сгенерировать сценарий коротких поездок с шагом 5 минут."""
    if days <= 0:
        raise ValueError("days должен быть больше 0")
    if battery_capacity_kwh <= 0.0 or fuel_tank_capacity_l <= 0.0:
        raise ValueError("ёмкости батареи и бака должны быть положительными")
    if start is None:
        start = datetime(2026, 1, 15, 0, 0, tzinfo=UTC)
    if start.tzinfo is None:
        start = start.replace(tzinfo=UTC)
    start = start.replace(second=0, microsecond=0)
    start_ts = start.timestamp()

    activities = _plan_ticks(outside_temp_c)
    battery_kwh = battery_capacity_kwh * initial_battery_percent / 100.0
    fuel_l = fuel_tank_capacity_l * initial_fuel_percent / 100.0
    current_odometer = odometer_km
    hours_per_tick = STEP_SECONDS / 3600.0
    base_kwh_per_km = 0.18 + max(0.0, 20.0 - outside_temp_c) * 0.004
    climate_kw = 2.5 if outside_temp_c < 5.0 else 0.8
    climate_default = outside_temp_c < 18.0 or outside_temp_c > 28.0

    expected_trips: list[SimulatedTrip] = []
    for day_index in range(days):
        day_start = start + timedelta(days=day_index)
        day_start_ts = day_start.timestamp()
        for start_minute, speeds, engine_on_plan in DAY_PLANS:
            trip_start = day_start_ts + start_minute * 60.0
            trip_end = trip_start + len(speeds) * STEP_SECONDS
            distance = sum(speed * hours_per_tick for speed in speeds)
            expected_trips.append(
                SimulatedTrip(
                    start_ts=trip_start,
                    end_ts=trip_end,
                    distance_km=distance,
                    engine_on=bool(engine_on_plan and outside_temp_c < 5.0),
                )
            )

    snapshots: list[Snapshot] = []
    total_ticks = days * TICKS_PER_DAY
    for tick in range(total_ticks + 1):
        ts = start_ts + tick * STEP_SECONDS
        if tick < total_ticks:
            tick_in_day = tick % TICKS_PER_DAY
            activity = activities.get(
                tick_in_day,
                _Activity(),
            )
            # Ночная зарядка после последней поездки.
            if (
                tick_in_day >= NIGHT_CHARGE_START_MINUTE // 5
                and not activity.charging
                and activity.speed_kmh == 0.0
                and battery_kwh < battery_capacity_kwh * NIGHT_CHARGE_TARGET_PERCENT / 100.0
            ):
                activity = _Activity(charging=True)
        else:
            activity = _Activity()

        battery_percent = _quantize_percent(battery_kwh / battery_capacity_kwh * 100.0)
        fuel_percent = _quantize_percent(fuel_l / fuel_tank_capacity_l * 100.0)
        snapshots.append(
            Snapshot(
                ts=ts,
                odometer_km=round(current_odometer, 1),
                battery_percent=battery_percent,
                fuel_percent=fuel_percent,
                speed_kmh=activity.speed_kmh,
                engine_on=activity.engine_on,
                climate_on=activity.climate_on,
                climate_auto=activity.climate_on,
                charging=activity.charging,
                plugged=activity.charging,
                outside_temp_c=outside_temp_c,
                cabin_temp_c=22.0 if activity.climate_on else 15.0,
                set_temp_left_c=22.0 if climate_default else None,
                set_temp_right_c=22.0 if climate_default else None,
                climate_fan_speed=3.0 if activity.climate_on else 0.0,
                steering_wheel_heating=False,
                seat_heat_driver=2.0 if activity.climate_on else 0.0,
                windshield_heating=activity.climate_on,
                front_defrost=False,
                rear_defrost=False,
            )
        )

        if tick == total_ticks:
            break

        distance_km = activity.speed_kmh * hours_per_tick
        if activity.charging:
            battery_kwh = min(
                battery_capacity_kwh * 0.9,
                battery_kwh + NIGHT_CHARGE_KWH_PER_TICK,
            )
        else:
            energy_kwh = distance_km * base_kwh_per_km
            if activity.climate_on:
                energy_kwh += climate_kw * hours_per_tick
            battery_kwh = max(0.0, battery_kwh - energy_kwh)
            if activity.engine_on:
                fuel_l = max(0.0, fuel_l - (distance_km * 0.08 + 0.3 * hours_per_tick))
        current_odometer += distance_km

    return SimulationResult(
        snapshots=tuple(snapshots),
        expected_trips=tuple(expected_trips),
        outside_temp_c=outside_temp_c,
    )
