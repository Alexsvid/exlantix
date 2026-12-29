from datetime import UTC, datetime

import pytest

from collector.analytics import calculate_report
from collector.segmentation import segment_trips
from collector.simulator import simulate_short_trips


def test_short_trip_scenario_is_segmented_like_expected() -> None:
    simulation = simulate_short_trips(
        days=1,
        start=datetime(2026, 1, 15, tzinfo=UTC),
        outside_temp_c=-5.0,
    )

    assert len(simulation.snapshots) == 24 * 12 + 1
    assert len(simulation.expected_trips) == 4

    trips = segment_trips(simulation.snapshots)
    assert len(trips) == len(simulation.expected_trips)

    for actual, expected in zip(trips, simulation.expected_trips, strict=False):
        assert actual.start_ts == pytest.approx(expected.start_ts)
        assert actual.end_ts == pytest.approx(expected.end_ts)
        assert actual.distance_km == pytest.approx(expected.distance_km, abs=0.25)

    total_distance = sum(trip.distance_km for trip in trips)
    assert total_distance == pytest.approx(18.833, abs=0.5)


def test_scenario_contains_parked_climate_consumption() -> None:
    simulation = simulate_short_trips(
        days=1,
        start=datetime(2026, 1, 15, tzinfo=UTC),
        outside_temp_c=-5.0,
    )
    report = calculate_report(simulation.snapshots, tz=UTC)

    assert len(report.days) == 1
    day = report.days[0]
    assert day.trips == 4
    assert day.parked_energy_kwh > 0.0
    assert day.parked_climate_energy_kwh > 0.0
    assert day.charged_energy_kwh > 0.0


def test_percent_values_stay_in_valid_range() -> None:
    simulation = simulate_short_trips(days=2)
    for snapshot in simulation.snapshots:
        assert snapshot.battery_percent is not None
        assert 0.0 <= snapshot.battery_percent <= 100.0
        assert snapshot.fuel_percent is not None
        assert 0.0 <= snapshot.fuel_percent <= 100.0
