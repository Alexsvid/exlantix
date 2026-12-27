from datetime import UTC, datetime

import pytest

from collector.models import Snapshot
from collector.segmentation import segment_trips


def ts(hour: int, minute: int) -> float:
    return datetime(2026, 1, 15, hour, minute, tzinfo=UTC).timestamp()


def snap(hour: int, minute: int, odometer: float) -> Snapshot:
    return Snapshot(ts=ts(hour, minute), odometer_km=odometer)


def test_simple_short_trip() -> None:
    snapshots = [
        snap(8, 0, 1000.0),
        snap(8, 5, 1001.5),
        snap(8, 10, 1003.0),
        snap(8, 15, 1004.5),
        snap(8, 20, 1004.5),
    ]

    trips = segment_trips(snapshots)

    assert len(trips) == 1
    trip = trips[0]
    assert trip.distance_km == pytest.approx(4.5)
    assert trip.duration_min == pytest.approx(15.0)
    assert trip.average_speed_kmh == pytest.approx(18.0)


def test_micro_stop_under_ten_minutes_is_merged() -> None:
    snapshots = [
        snap(8, 0, 1000.0),
        snap(8, 5, 1001.5),
        snap(8, 10, 1001.5),
        snap(8, 15, 1003.0),
        snap(8, 20, 1004.5),
    ]

    trips = segment_trips(snapshots)

    assert len(trips) == 1
    assert trips[0].distance_km == pytest.approx(4.5)
    assert trips[0].duration_min == pytest.approx(20.0)


def test_two_empty_samples_split_trips() -> None:
    snapshots = [
        snap(8, 0, 1000.0),
        snap(8, 5, 1001.5),
        snap(8, 10, 1001.5),
        snap(8, 15, 1001.5),
        snap(8, 20, 1003.0),
        snap(8, 25, 1004.5),
    ]

    trips = segment_trips(snapshots)

    assert len(trips) == 2
    assert trips[0].distance_km == pytest.approx(1.5)
    assert trips[1].distance_km == pytest.approx(3.0)
    assert trips[1].start_ts == ts(8, 15)


def test_odometer_rollback_is_not_a_trip() -> None:
    snapshots = [
        snap(8, 0, 1000.0),
        snap(8, 5, 1001.5),
        snap(8, 10, 0.0),
        snap(8, 15, 1003.0),
        snap(8, 20, 1004.5),
    ]

    trips = segment_trips(snapshots)

    assert len(trips) == 1
    assert trips[0].distance_km == pytest.approx(4.5)
    assert trips[0].end_odometer_km == pytest.approx(1004.5)


def test_noise_below_min_distance_is_ignored() -> None:
    snapshots = [
        snap(8, 0, 1000.0),
        snap(8, 5, 1000.05),
    ]

    assert segment_trips(snapshots) == []
