"""Тесты накопительной статистики расхода."""

from __future__ import annotations

import pytest

from exlantix.stats import ConsumptionTracker
from exlantix.telemetry import Telemetry


def _sample(**values):
    return Telemetry(vin="TESTVIN0000000001", **values)


def test_first_sample_only_sets_baseline() -> None:
    tracker = ConsumptionTracker(battery_capacity_kwh=80.0, fuel_tank_capacity_l=60.0)

    assert tracker.update(_sample(odometer_km=1000.0, battery_percent=80.0, fuel_percent=50.0))

    assert tracker.distance_km == 0.0
    assert tracker.fuel_used_l == 0.0
    assert tracker.energy_used_kwh == 0.0
    assert tracker.fuel_l_per_100km is None
    assert tracker.energy_kwh_per_100km is None


def test_drive_counts_distance_fuel_and_energy() -> None:
    tracker = ConsumptionTracker(battery_capacity_kwh=80.0, fuel_tank_capacity_l=60.0)
    tracker.update(_sample(odometer_km=1000.0, battery_percent=80.0, fuel_percent=50.0))

    tracker.update(_sample(odometer_km=1100.0, battery_percent=60.0, fuel_percent=40.0))

    assert tracker.distance_km == pytest.approx(100.0)
    assert tracker.fuel_used_l == pytest.approx(6.0)
    assert tracker.energy_used_kwh == pytest.approx(16.0)
    assert tracker.fuel_l_per_100km == pytest.approx(6.0)
    assert tracker.energy_kwh_per_100km == pytest.approx(16.0)


def test_charging_counts_but_parked_discharge_does_not() -> None:
    tracker = ConsumptionTracker(battery_capacity_kwh=80.0, fuel_tank_capacity_l=60.0)
    tracker.update(_sample(odometer_km=1000.0, battery_percent=50.0))

    tracker.update(
        _sample(
            odometer_km=1000.0,
            battery_percent=60.0,
            charging=True,
            plugged=True,
        )
    )
    assert tracker.energy_charged_kwh == pytest.approx(8.0)

    # Падение SOC на стоянке не считается расходом на 100 км.
    tracker.update(_sample(odometer_km=1000.0, battery_percent=55.0, charging=False))
    assert tracker.energy_used_kwh == 0.0

    # Следующая поездка считается от последнего опорного значения.
    tracker.update(_sample(odometer_km=1100.0, battery_percent=45.0))
    assert tracker.energy_used_kwh == pytest.approx(8.0)


def test_refuel_is_not_negative_consumption() -> None:
    tracker = ConsumptionTracker(battery_capacity_kwh=80.0, fuel_tank_capacity_l=60.0)
    tracker.update(_sample(odometer_km=1000.0, fuel_percent=50.0))

    # Заправка: уровень вырос, расход не должен уменьшиться.
    tracker.update(_sample(odometer_km=1000.0, fuel_percent=70.0))
    assert tracker.fuel_used_l == 0.0

    tracker.update(_sample(odometer_km=1100.0, fuel_percent=60.0))
    assert tracker.fuel_used_l == pytest.approx(6.0)


def test_backward_odometer_jump_is_ignored() -> None:
    tracker = ConsumptionTracker()
    tracker.update(_sample(odometer_km=1000.0))

    # Сбой TSP: одометр на один опрос вернулся к старому/нулевому значению.
    tracker.update(_sample(odometer_km=10.0))
    assert tracker.distance_km == 0.0
    assert tracker.last_odometer_km == 1000.0

    tracker.update(_sample(odometer_km=110.0))
    assert tracker.distance_km == 0.0
    assert tracker.last_odometer_km == 1000.0

    tracker.update(_sample(odometer_km=1100.0))
    assert tracker.distance_km == pytest.approx(100.0)
    assert tracker.last_odometer_km == 1100.0


def test_zero_odometer_glitch_does_not_double_distance() -> None:
    tracker = ConsumptionTracker()
    tracker.update(_sample(odometer_km=0.0))
    tracker.update(_sample(odometer_km=5059.0))
    tracker.update(_sample(odometer_km=0.0))
    tracker.update(_sample(odometer_km=5142.0))

    assert tracker.distance_km == pytest.approx(5142.0)
    assert tracker.last_odometer_km == pytest.approx(5142.0)


def test_missing_values_keep_counters() -> None:
    tracker = ConsumptionTracker(battery_capacity_kwh=80.0, fuel_tank_capacity_l=60.0)
    tracker.update(_sample(odometer_km=1000.0, battery_percent=80.0, fuel_percent=50.0))
    tracker.update(_sample())

    assert tracker.distance_km == 0.0
    assert tracker.fuel_used_l == 0.0
    assert tracker.energy_used_kwh == 0.0


def test_capacity_is_required_for_derived_values() -> None:
    tracker = ConsumptionTracker()
    tracker.update(_sample(odometer_km=1000.0, battery_percent=80.0, fuel_percent=50.0))
    tracker.update(_sample(odometer_km=1100.0, battery_percent=70.0, fuel_percent=40.0))

    assert tracker.fuel_volume_l is None
    assert tracker.fuel_l_per_100km is None
    assert tracker.energy_kwh_per_100km is None


def test_restore_roundtrip_keeps_counters_and_baselines() -> None:
    tracker = ConsumptionTracker(battery_capacity_kwh=80.0, fuel_tank_capacity_l=60.0)
    tracker.update(_sample(odometer_km=1000.0, battery_percent=80.0, fuel_percent=50.0))
    tracker.update(_sample(odometer_km=1100.0, battery_percent=70.0, fuel_percent=40.0))

    restored = ConsumptionTracker(battery_capacity_kwh=80.0, fuel_tank_capacity_l=60.0)
    restored.restore(tracker.to_dict())

    assert restored.distance_km == pytest.approx(100.0)
    assert restored.fuel_used_l == pytest.approx(6.0)
    assert restored.energy_used_kwh == pytest.approx(8.0)
    assert restored.last_odometer_km == pytest.approx(1100.0)
    assert restored.last_battery_percent == pytest.approx(70.0)
    assert restored.last_fuel_percent == pytest.approx(40.0)


def test_counters_do_not_accumulate_float_noise() -> None:
    """Сумма многих приращений не должна давать хвост вида 43.599999999999994."""
    tracker = ConsumptionTracker(battery_capacity_kwh=82.0)
    tracker.update(_sample(odometer_km=1000.0, battery_percent=100.0))

    for step in range(1, 60):
        tracker.update(
            _sample(odometer_km=1000.0 + step * 10, battery_percent=100.0 - step)
        )

    # 59 шагов по 1 % от 82 кВт·ч = 48.38 кВт·ч.
    assert repr(tracker.energy_used_kwh) == "48.38"
    assert repr(tracker.distance_km) == "590.0"


def test_restore_rounds_legacy_float_noise() -> None:
    """Старые значения из Store с хвостом должны округляться при загрузке."""
    tracker = ConsumptionTracker(battery_capacity_kwh=82.0)
    tracker.restore(
        {
            "version": 1,
            "distance_km": 100.00000000000001,
            "energy_charged_kwh": 43.599999999999994,
        }
    )

    assert repr(tracker.distance_km) == "100.0"
    assert repr(tracker.energy_charged_kwh) == "43.6"


def test_restore_repairs_doubled_distance() -> None:
    """Старый баг с откатом одометра не должен оставлять пробег больше одометра."""
    tracker = ConsumptionTracker()
    tracker.restore(
        {
            "version": 1,
            "distance_km": 10201.0,
            "last_odometer_km": 5142.0,
        }
    )

    assert tracker.distance_km == pytest.approx(5142.0)
    assert tracker.last_odometer_km == pytest.approx(5142.0)
