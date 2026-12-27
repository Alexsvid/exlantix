"""Сегментация 5-минутных снимков в поездки.

На интервале 5 минут поездка 4–5 км даёт всего несколько точек, поэтому
границы поездки определяются по положительным приростам одометра.
Одиночный сэмпл без прироста (остановка/светофор до 5 минут) склеивает
соседние интервалы в одну поездку; два и более сэмпла без прироста
разрывают поездку.
"""

from __future__ import annotations

import math
from collections.abc import Iterable
from dataclasses import dataclass

from .models import Snapshot, Trip


@dataclass(frozen=True)
class _MovementInterval:
    start_ts: float
    end_ts: float
    start_odometer_km: float
    end_odometer_km: float
    distance_km: float


def _valid_odometer(value: float | None) -> float | None:
    if value is None:
        return None
    if not math.isfinite(value) or value < 0.0:
        return None
    return float(value)


def segment_trips(
    snapshots: Iterable[Snapshot],
    *,
    merge_gap_seconds: float = 300.0,
    min_distance_km: float = 0.1,
) -> list[Trip]:
    """Выделить поездки из отсортированных/неотсортированных снимков."""
    if merge_gap_seconds < 0:
        raise ValueError("merge_gap_seconds не может быть отрицательным")
    if min_distance_km < 0:
        raise ValueError("min_distance_km не может быть отрицательным")

    ordered = sorted(snapshots, key=lambda item: item.ts)
    if not ordered:
        return []

    # Дубликаты времени (например, после ручного импорта) оставляем в одном
    # экземпляре — последнем значении.
    unique: list[Snapshot] = []
    for sample in ordered:
        if unique and unique[-1].ts == sample.ts:
            unique[-1] = sample
        else:
            unique.append(sample)

    intervals: list[_MovementInterval] = []
    anchor_odometer: float | None = None
    previous: Snapshot | None = None

    for sample in unique:
        odometer = _valid_odometer(sample.odometer_km)
        if previous is None:
            previous = sample
            if odometer is not None:
                anchor_odometer = odometer
            continue

        if odometer is None:
            previous = sample
            continue

        if anchor_odometer is None:
            anchor_odometer = odometer
            previous = sample
            continue

        if odometer < anchor_odometer:
            # Сбой TSP (0 или устаревшее значение). Не сдвигаем опорную точку,
            # иначе следующий нормальный сэмпл даст ложный гигантский пробег.
            previous = sample
            continue

        delta = odometer - anchor_odometer
        if delta > 0.0:
            if sample.ts > previous.ts:
                intervals.append(
                    _MovementInterval(
                        start_ts=previous.ts,
                        end_ts=sample.ts,
                        start_odometer_km=anchor_odometer,
                        end_odometer_km=odometer,
                        distance_km=delta,
                    )
                )
            anchor_odometer = odometer

        previous = sample

    if not intervals:
        return []

    groups: list[list[_MovementInterval]] = [[intervals[0]]]
    for interval in intervals[1:]:
        gap = interval.start_ts - groups[-1][-1].end_ts
        if gap <= merge_gap_seconds:
            groups[-1].append(interval)
        else:
            groups.append([interval])

    trips: list[Trip] = []
    for group in groups:
        distance = sum(item.distance_km for item in group)
        start_ts = group[0].start_ts
        end_ts = group[-1].end_ts
        if distance < min_distance_km or end_ts <= start_ts:
            continue
        trips.append(
            Trip(
                start_ts=start_ts,
                end_ts=end_ts,
                distance_km=distance,
                start_odometer_km=group[0].start_odometer_km,
                end_odometer_km=group[-1].end_odometer_km,
            )
        )
    return trips
