from collector.models import Snapshot, StateEvent
from collector.storage import CollectorStorage


def test_snapshot_roundtrip_preserves_booleans_and_none() -> None:
    storage = CollectorStorage(":memory:")
    try:
        snapshot = Snapshot(
            ts=1000.0,
            odometer_km=1000.5,
            battery_percent=80.0,
            fuel_percent=None,
            speed_kmh=0.0,
            engine_on=False,
            climate_on=True,
            climate_auto=None,
            charging=False,
            plugged=None,
            outside_temp_c=-5.0,
            cabin_temp_c=None,
            set_temp_left_c=22.0,
            set_temp_right_c=None,
            climate_fan_speed=3.0,
            steering_wheel_heating=None,
            seat_heat_driver=2.0,
            windshield_heating=True,
            front_defrost=False,
            rear_defrost=None,
        )
        assert storage.upsert_snapshots([snapshot]) == 1
        loaded = storage.get_snapshots()
        assert loaded == [snapshot]
    finally:
        storage.close()


def test_raw_states_and_sync_cursor() -> None:
    storage = CollectorStorage(":memory:")
    try:
        events = [
            StateEvent("sensor.car_odometer", 1000.0, "1000.0"),
            StateEvent("sensor.car_odometer", 1000.0, "1000.1"),
            StateEvent("binary_sensor.car_engine_running", 1005.0, "on"),
        ]
        assert storage.insert_raw_states(events) == 3
        assert storage.count_raw_states() == 2
        assert storage.get_last_sync_ts() is None
        storage.set_last_sync_ts(1010.0)
        assert storage.get_last_sync_ts() == 1010.0
    finally:
        storage.close()


def test_snapshots_can_be_filtered(tmp_path) -> None:
    storage = CollectorStorage(tmp_path / "collector.sqlite3")
    try:
        snapshots = [
            Snapshot(ts=1000.0, odometer_km=1.0),
            Snapshot(ts=1300.0, odometer_km=2.0),
            Snapshot(ts=1600.0, odometer_km=3.0),
        ]
        storage.upsert_snapshots(snapshots)
        storage.upsert_snapshots([Snapshot(ts=1300.0, odometer_km=2.5)])
        assert storage.count_snapshots() == 3
        assert [item.odometer_km for item in storage.get_snapshots(1300.0, 1600.0)] == [
            2.5,
            3.0,
        ]
    finally:
        storage.close()
