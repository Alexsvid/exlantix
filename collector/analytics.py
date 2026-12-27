"""Агрегация энергии, топлива и пробега по дням и поездкам."""

from __future__ import annotations

import bisect
import itertools
from collections import defaultdict
from collections.abc import Iterable
from dataclasses import dataclass
from datetime import UTC, datetime, tzinfo

from .models import Snapshot
from .segmentation import segment_trips


@dataclass(frozen=True)
class DaySummary:
    """Итоги одного дня.

    ``parked_energy_kwh`` включает всю энергию, потраченную без движения
    (в том числе климат/прогрев); ``parked_climate_energy_kwh`` — только ту
    часть, где на сэмплах был включён климат. Из-за шага 5 минут привязка
    к моменту включения/выключения имеет погрешность до 5 минут.
    """

    date: str
    trips: int = 0
    distance_km: float = 0.0
    driving_energy_kwh: float = 0.0
    parked_energy_kwh: float = 0.0
    parked_climate_energy_kwh: float = 0.0
    driving_fuel_l: float = 0.0
    parked_fuel_l: float = 0.0
    charged_energy_kwh: float = 0.0
    outside_temp_avg_c: float | None = None

    @property
    def total_energy_kwh(self) -> float:
        return self.driving_energy_kwh + self.parked_energy_kwh

    @property
    def driving_energy_kwh_per_100km(self) -> float | None:
        return _per_100km(self.driving_energy_kwh, self.distance_km)

    @property
    def total_energy_kwh_per_100km(self) -> float | None:
        return _per_100km(self.total_energy_kwh, self.distance_km)

    @property
    def driving_fuel_l_per_100km(self) -> float | None:
        return _per_100km(self.driving_fuel_l, self.distance_km)


@dataclass(frozen=True)
class TripUsage:
    """Оценка расхода по одной поездке (на короткой поездке она шумная)."""

    start_ts: float
    end_ts: float
    distance_km: float
    duration_min: float
    average_speed_kmh: float | None
    driving_energy_kwh: float
    parked_energy_kwh: float
    driving_fuel_l: float
    parked_fuel_l: float
    engine_used: bool
    climate_used: bool
    outside_temp_avg_c: float | None
    battery_start_percent: float | None
    battery_end_percent: float | None
    fuel_start_percent: float | None
    fuel_end_percent: float | None

    @property
    def driving_energy_kwh_per_100km(self) -> float | None:
        return _per_100km(self.driving_energy_kwh, self.distance_km)

    @property
    def driving_fuel_l_per_100km(self) -> float | None:
        return _per_100km(self.driving_fuel_l, self.distance_km)


@dataclass(frozen=True)
class CollectorReport:
    days: tuple[DaySummary, ...]
    trips: tuple[TripUsage, ...]


@dataclass(frozen=True)
class _IntervalUsage:
    start_ts: float
    end_ts: float
    moved: bool
    distance_km: float
    driving_energy_kwh: float
    parked_energy_kwh: float
    parked_climate_energy_kwh: float
    driving_fuel_l: float
    parked_fuel_l: float
    charged_energy_kwh: float


@dataclass
class _DayAccumulator:
    trips: int = 0
    distance_km: float = 0.0
    driving_energy_kwh: float = 0.0
    parked_energy_kwh: float = 0.0
    parked_climate_energy_kwh: float = 0.0
    driving_fuel_l: float = 0.0
    parked_fuel_l: float = 0.0
    charged_energy_kwh: float = 0.0


def _per_100km(amount: float, distance_km: float) -> float | None:
    if distance_km <= 0.0:
        return None
    return amount / distance_km * 100.0


def _local_date(ts: float, tz: tzinfo | None) -> str:
    moment = datetime.fromtimestamp(ts, tz=UTC)
    moment = moment.astimezone(tz) if tz is not None else moment.astimezone()
    return moment.date().isoformat()


def _dedup_sorted(snapshots: Iterable[Snapshot]) -> list[Snapshot]:
    ordered = sorted(snapshots, key=lambda item: item.ts)
    unique: list[Snapshot] = []
    for sample in ordered:
        if unique and unique[-1].ts == sample.ts:
            unique[-1] = sample
        else:
            unique.append(sample)
    return unique


def _interval_usages(
    snapshots: list[Snapshot],
    *,
    battery_capacity_kwh: float,
    fuel_tank_capacity_l: float,
    max_interval_seconds: float,
) -> list[_IntervalUsage | None]:
    # Список выровнен по парам snapshots[i] -> snapshots[i+1]: None означает
    # пропуск интервала (дыра в данных, сбой одометра и т.п.).
    usages: list[_IntervalUsage | None] = []
    anchor_odometer: float | None = None

    for previous, current in itertools.pairwise(snapshots):
        delta_t = current.ts - previous.ts
        if previous.odometer_km is not None and anchor_odometer is None:
            anchor_odometer = float(previous.odometer_km)

        if delta_t <= 0.0 or delta_t > max_interval_seconds:
            if current.odometer_km is not None and (
                anchor_odometer is None or current.odometer_km >= anchor_odometer
            ):
                # Не приписываем расход через дыру, но сдвигаем опорную точку,
                # чтобы расстояние не посчиталось дважды.
                anchor_odometer = float(current.odometer_km)
            usages.append(None)
            continue

        if previous.odometer_km is None or current.odometer_km is None:
            if current.odometer_km is not None and (
                anchor_odometer is None or current.odometer_km >= anchor_odometer
            ):
                anchor_odometer = float(current.odometer_km)
            usages.append(None)
            continue

        if anchor_odometer is None:
            anchor_odometer = float(previous.odometer_km)

        if current.odometer_km < anchor_odometer:
            # Сбой/откат одометра: не приписываем изменение SOC неизвестному
            # интервалу и не сдвигаем опорную точку вниз.
            usages.append(None)
            continue

        odometer_delta = current.odometer_km - anchor_odometer
        moved = odometer_delta > 0.0
        anchor_odometer = float(current.odometer_km)
        driving_energy = 0.0
        parked_energy = 0.0
        parked_climate = 0.0
        driving_fuel = 0.0
        parked_fuel = 0.0
        charged_energy = 0.0

        if (
            battery_capacity_kwh > 0.0
            and previous.battery_percent is not None
            and current.battery_percent is not None
        ):
            soc_drop = previous.battery_percent - current.battery_percent
            if soc_drop > 0.0:
                energy = soc_drop * battery_capacity_kwh / 100.0
                if moved:
                    driving_energy = energy
                else:
                    parked_energy = energy
                    if previous.climate_on or current.climate_on:
                        parked_climate = energy
            elif soc_drop < 0.0 and (
                previous.charging or current.charging or previous.plugged or current.plugged
            ):
                charged_energy = -soc_drop * battery_capacity_kwh / 100.0

        if (
            fuel_tank_capacity_l > 0.0
            and previous.fuel_percent is not None
            and current.fuel_percent is not None
        ):
            fuel_drop = previous.fuel_percent - current.fuel_percent
            if fuel_drop > 0.0:
                fuel_l = fuel_drop * fuel_tank_capacity_l / 100.0
                if moved:
                    driving_fuel = fuel_l
                else:
                    parked_fuel = fuel_l

        usages.append(
            _IntervalUsage(
                start_ts=previous.ts,
                end_ts=current.ts,
                moved=moved,
                distance_km=odometer_delta if moved else 0.0,
                driving_energy_kwh=driving_energy,
                parked_energy_kwh=parked_energy,
                parked_climate_energy_kwh=parked_climate,
                driving_fuel_l=driving_fuel,
                parked_fuel_l=parked_fuel,
                charged_energy_kwh=charged_energy,
            )
        )
    return usages


def calculate_report(
    snapshots: Iterable[Snapshot],
    *,
    battery_capacity_kwh: float = 40.0,
    fuel_tank_capacity_l: float = 67.0,
    merge_gap_seconds: float = 300.0,
    max_interval_seconds: float = 900.0,
    tz: tzinfo | None = None,
) -> CollectorReport:
    """Построить отчёт по дням и поездкам из нормализованных снимков."""
    ordered = _dedup_sorted(snapshots)
    trips = segment_trips(ordered, merge_gap_seconds=merge_gap_seconds)
    usages = _interval_usages(
        ordered,
        battery_capacity_kwh=battery_capacity_kwh,
        fuel_tank_capacity_l=fuel_tank_capacity_l,
        max_interval_seconds=max_interval_seconds,
    )

    accumulators: dict[str, _DayAccumulator] = defaultdict(_DayAccumulator)
    for usage in usages:
        if usage is None:
            continue
        day = accumulators[_local_date(usage.start_ts, tz)]
        day.distance_km += usage.distance_km
        day.driving_energy_kwh += usage.driving_energy_kwh
        day.parked_energy_kwh += usage.parked_energy_kwh
        day.parked_climate_energy_kwh += usage.parked_climate_energy_kwh
        day.driving_fuel_l += usage.driving_fuel_l
        day.parked_fuel_l += usage.parked_fuel_l
        day.charged_energy_kwh += usage.charged_energy_kwh

    for trip in trips:
        accumulators[_local_date(trip.start_ts, tz)].trips += 1

    temperatures: dict[str, list[float]] = defaultdict(list)
    for sample in ordered:
        if sample.outside_temp_c is not None:
            temperatures[_local_date(sample.ts, tz)].append(sample.outside_temp_c)

    days: list[DaySummary] = []
    for date in sorted(accumulators):
        acc = accumulators[date]
        temps = temperatures.get(date)
        days.append(
            DaySummary(
                date=date,
                trips=acc.trips,
                distance_km=acc.distance_km,
                driving_energy_kwh=acc.driving_energy_kwh,
                parked_energy_kwh=acc.parked_energy_kwh,
                parked_climate_energy_kwh=acc.parked_climate_energy_kwh,
                driving_fuel_l=acc.driving_fuel_l,
                parked_fuel_l=acc.parked_fuel_l,
                charged_energy_kwh=acc.charged_energy_kwh,
                outside_temp_avg_c=(sum(temps) / len(temps)) if temps else None,
            )
        )

    snapshot_times = [sample.ts for sample in ordered]
    trip_usages: list[TripUsage] = []
    for trip in trips:
        left = bisect.bisect_left(snapshot_times, trip.start_ts)
        right = bisect.bisect_right(snapshot_times, trip.end_ts)
        trip_samples = ordered[left:right]
        trip_intervals = [
            item for item in usages[left : max(left, right - 1)] if item is not None
        ]

        outside_values = [
            sample.outside_temp_c
            for sample in trip_samples
            if sample.outside_temp_c is not None
        ]
        battery_values = [
            sample.battery_percent
            for sample in trip_samples
            if sample.battery_percent is not None
        ]
        fuel_values = [
            sample.fuel_percent
            for sample in trip_samples
            if sample.fuel_percent is not None
        ]
        trip_usages.append(
            TripUsage(
                start_ts=trip.start_ts,
                end_ts=trip.end_ts,
                distance_km=trip.distance_km,
                duration_min=trip.duration_min,
                average_speed_kmh=trip.average_speed_kmh,
                driving_energy_kwh=sum(item.driving_energy_kwh for item in trip_intervals),
                parked_energy_kwh=sum(item.parked_energy_kwh for item in trip_intervals),
                driving_fuel_l=sum(item.driving_fuel_l for item in trip_intervals),
                parked_fuel_l=sum(item.parked_fuel_l for item in trip_intervals),
                engine_used=any(sample.engine_on for sample in trip_samples),
                climate_used=any(sample.climate_on for sample in trip_samples),
                outside_temp_avg_c=(
                    sum(outside_values) / len(outside_values) if outside_values else None
                ),
                battery_start_percent=battery_values[0] if battery_values else None,
                battery_end_percent=battery_values[-1] if battery_values else None,
                fuel_start_percent=fuel_values[0] if fuel_values else None,
                fuel_end_percent=fuel_values[-1] if fuel_values else None,
            )
        )

    return CollectorReport(days=tuple(days), trips=tuple(trip_usages))
