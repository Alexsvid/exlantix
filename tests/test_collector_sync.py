from datetime import UTC, datetime

from collector.config import CollectorConfig
from collector.models import StateEvent
from collector.storage import CollectorStorage
from collector.sync import sync_history


class FakeClient:
    def __init__(self, windows: dict[tuple[float, float], list[StateEvent]]) -> None:
        self.windows = windows
        self.calls: list[tuple[list[str], float, float]] = []

    def get_history(
        self,
        entity_ids: list[str],
        start_ts: float,
        end_ts: float,
    ) -> list[StateEvent]:
        self.calls.append((list(entity_ids), start_ts, end_ts))
        return self.windows.get((start_ts, end_ts), [])


def _ts(hour: int, minute: int) -> float:
    return datetime(2026, 1, 15, hour, minute, tzinfo=UTC).timestamp()


def test_sync_builds_snapshots_and_cursor(tmp_path) -> None:
    config = CollectorConfig(
        ha_url="http://ha",
        db_path=str(tmp_path / "collector.sqlite3"),
        lookback_seconds=3600,
    )
    start = _ts(12, 0)
    end = _ts(12, 10)
    fetch_start = start - 3600
    events = [
        StateEvent("sensor.exlantix_000001_odometer", fetch_start + 5, "1000.0"),
        StateEvent("sensor.exlantix_000001_battery_level", fetch_start + 5, "80"),
        StateEvent("binary_sensor.exlantix_000001_engine_running", fetch_start + 5, "off"),
        StateEvent("sensor.exlantix_000001_odometer", _ts(12, 5), "1004.5"),
        StateEvent("binary_sensor.exlantix_000001_engine_running", _ts(12, 5), "on"),
    ]
    client = FakeClient({(fetch_start, end): events})
    storage = CollectorStorage(config.db_path)
    try:
        result = sync_history(
            config,
            client,
            storage,
            start=datetime.fromtimestamp(start, tz=UTC),
            end=datetime.fromtimestamp(end, tz=UTC),
        )
        assert result.fetched_events == 5
        assert result.saved_snapshots == 3
        assert result.cursor_updated is True
        assert storage.get_last_sync_ts() == end
        snapshots = storage.get_snapshots()
        assert [snapshot.ts for snapshot in snapshots] == [start, _ts(12, 5), end]
        assert snapshots[0].odometer_km == 1000.0
        assert snapshots[1].odometer_km == 1004.5
        assert snapshots[2].odometer_km == 1004.5
        assert snapshots[1].engine_on is True
    finally:
        storage.close()

    assert client.calls[0][0][0] == "sensor.exlantix_000001_odometer"
    assert client.calls[0][1] == fetch_start
    assert client.calls[0][2] == end


def test_empty_response_does_not_advance_cursor(tmp_path) -> None:
    config = CollectorConfig(
        ha_url="http://ha",
        db_path=str(tmp_path / "collector.sqlite3"),
        lookback_seconds=0,
    )
    start = _ts(12, 0)
    end = _ts(12, 5)
    client = FakeClient({(start, end): []})
    storage = CollectorStorage(config.db_path)
    try:
        result = sync_history(
            config,
            client,
            storage,
            start=start,
            end=end,
        )
        assert result.fetched_events == 0
        assert result.saved_snapshots == 0
        assert result.cursor_updated is False
        assert storage.get_last_sync_ts() is None
    finally:
        storage.close()
