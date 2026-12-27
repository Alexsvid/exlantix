from datetime import UTC, datetime

import pytest

from collector.analytics import calculate_report
from collector.models import Snapshot


def ts(hour: int, minute: int) -> float:
    return datetime(2026, 1, 15, hour, minute, tzinfo=UTC).timestamp()


def snap(
    hour: int,
    minute: int,
    *,
    odometer: float,
    battery: float | None = None,
    fuel: float | None = None,
    climate: bool | None = None,
    charging: bool = False,
) -> Snapshot:
    return Snapshot(
        ts=ts(hour, minute),
        odometer_km=odometer,
        battery_percent=battery,
        fuel_percent=fuel,
        climate_on=climate,
        charging=charging,
        plugged=charging,
    )


def test_daily_report_separates_driving_parked_and_charging() -> None:
    snapshots = [
        snap(8, 0, odometer=1000.0, battery=80.0, fuel=50.0, climate=True),
        snap(8, 5, odometer=1000.0, battery=79.0, fuel=50.0, climate=True),
        snap(8, 10, odometer=1004.0, battery=78.0, fuel=49.0, climate=False),
        snap(8, 15, odometer=1004.0, battery=80.0, fuel=49.0, charging=True),
    ]

    report = calculate_report(snapshots)

    assert len(report.days) == 1
    day = report.days[0]
    assert day.trips == 1
    assert day.distance_km == pytest.approx(4.0)
    assert day.driving_energy_kwh == pytest.approx(0.4)
    assert day.parked_energy_kwh == pytest.approx(0.4)
    assert day.parked_climate_energy_kwh == pytest.approx(0.4)
    assert day.charged_energy_kwh == pytest.approx(0.8)
    assert day.driving_fuel_l == pytest.approx(0.67)
    assert day.parked_fuel_l == pytest.approx(0.0)
    assert day.driving_energy_kwh_per_100km == pytest.approx(10.0)
    assert day.total_energy_kwh_per_100km == pytest.approx(20.0)
    assert day.driving_fuel_l_per_100km == pytest.approx(16.75)

    assert len(report.trips) == 1
    trip = report.trips[0]
    assert trip.distance_km == pytest.approx(4.0)
    assert trip.driving_energy_kwh == pytest.approx(0.4)
    assert trip.driving_fuel_l == pytest.approx(0.67)
    assert trip.climate_used is True
    assert trip.engine_used is False


def test_long_gap_is_not_attributed_to_consumption() -> None:
    snapshots = [
        snap(8, 0, odometer=1000.0, battery=80.0),
        snap(8, 20, odometer=1000.0, battery=70.0),
    ]

    report = calculate_report(snapshots)

    # Интервал слишком длинный, поэтому ни расход, ни зарядка не приписаны.
    assert report.days == ()


def test_negative_odometer_delta_is_ignored() -> None:
    snapshots = [
        snap(8, 0, odometer=1004.0, battery=80.0),
        snap(8, 5, odometer=0.0, battery=79.0),
        snap(8, 10, odometer=1005.0, battery=78.0),
    ]

    report = calculate_report(snapshots)

    assert report.days[0].distance_km == pytest.approx(1.0)
    assert report.days[0].driving_energy_kwh == pytest.approx(0.4)
