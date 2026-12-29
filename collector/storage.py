"""SQLite-хранилище коллектора.

Хранит сырые состояния HA, нормализованные 5-минутные снимки и курсор
синхронизации. База живёт на HTPC и не должна попадать в git.
"""

from __future__ import annotations

import sqlite3
from collections.abc import Iterable, Mapping
from dataclasses import asdict
from pathlib import Path
from typing import Self

from .models import BOOLEAN_FIELDS, SNAPSHOT_FIELDS, Snapshot, StateEvent


class CollectorStorage:
    """Небольшая обёртка над SQLite без внешних зависимостей."""

    def __init__(self, path: str | Path) -> None:
        self.path = Path(path)
        if str(self.path) != ":memory:":
            self.path.parent.mkdir(parents=True, exist_ok=True)
        self._conn = sqlite3.connect(str(self.path))
        self._conn.row_factory = sqlite3.Row
        self._ensure_schema()

    def __enter__(self) -> Self:
        return self

    def __exit__(self, *exc_info: object) -> None:
        self.close()

    def close(self) -> None:
        self._conn.close()

    def _ensure_schema(self) -> None:
        self._conn.execute(
            """
            CREATE TABLE IF NOT EXISTS raw_states (
                entity_id TEXT NOT NULL,
                ts REAL NOT NULL,
                state TEXT NOT NULL,
                PRIMARY KEY (entity_id, ts)
            )
            """
        )
        snapshot_columns = ",\n    ".join(f"{name} REAL" for name in SNAPSHOT_FIELDS)
        self._conn.execute(
            f"""
            CREATE TABLE IF NOT EXISTS snapshots (
                ts REAL PRIMARY KEY,
                {snapshot_columns}
            )
            """
        )
        self._conn.execute(
            """
            CREATE TABLE IF NOT EXISTS sync_state (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL
            )
            """
        )
        self._conn.commit()

    def insert_raw_states(self, events: Iterable[StateEvent]) -> int:
        rows = [
            (event.entity_id, float(event.ts), event.state)
            for event in events
        ]
        if not rows:
            return 0
        self._conn.executemany(
            """
            INSERT INTO raw_states(entity_id, ts, state)
            VALUES (?, ?, ?)
            ON CONFLICT(entity_id, ts) DO UPDATE SET state = excluded.state
            """,
            rows,
        )
        self._conn.commit()
        return len(rows)

    def upsert_snapshots(self, snapshots: Iterable[Snapshot]) -> int:
        items = list(snapshots)
        if not items:
            return 0
        columns = ["ts", *SNAPSHOT_FIELDS]
        placeholders = ", ".join("?" for _ in columns)
        update_columns = ", ".join(
            f"{name} = excluded.{name}" for name in SNAPSHOT_FIELDS
        )
        self._conn.executemany(
            f"""
            INSERT INTO snapshots({", ".join(columns)})
            VALUES ({placeholders})
            ON CONFLICT(ts) DO UPDATE SET
                {update_columns}
            """,
            [self._snapshot_to_row(snapshot) for snapshot in items],
        )
        self._conn.commit()
        return len(items)

    def get_snapshots(
        self,
        start_ts: float | None = None,
        end_ts: float | None = None,
    ) -> list[Snapshot]:
        conditions: list[str] = []
        params: list[float] = []
        if start_ts is not None:
            conditions.append("ts >= ?")
            params.append(float(start_ts))
        if end_ts is not None:
            conditions.append("ts <= ?")
            params.append(float(end_ts))
        where = f" WHERE {' AND '.join(conditions)}" if conditions else ""
        cursor = self._conn.execute(
            "SELECT * FROM snapshots" + where + " ORDER BY ts ASC",
            params,
        )
        return [self._snapshot_from_row(row) for row in cursor]

    def count_snapshots(self) -> int:
        row = self._conn.execute("SELECT COUNT(*) AS count FROM snapshots").fetchone()
        return int(row["count"]) if row is not None else 0

    def count_raw_states(self) -> int:
        row = self._conn.execute("SELECT COUNT(*) AS count FROM raw_states").fetchone()
        return int(row["count"]) if row is not None else 0

    def get_last_sync_ts(self) -> float | None:
        row = self._conn.execute(
            "SELECT value FROM sync_state WHERE key = ?",
            ("last_sync_ts",),
        ).fetchone()
        if row is None:
            return None
        try:
            return float(row["value"])
        except (TypeError, ValueError):
            return None

    def set_last_sync_ts(self, ts: float) -> None:
        self._conn.execute(
            """
            INSERT INTO sync_state(key, value)
            VALUES (?, ?)
            ON CONFLICT(key) DO UPDATE SET value = excluded.value
            """,
            ("last_sync_ts", repr(float(ts))),
        )
        self._conn.commit()

    def _snapshot_to_row(self, snapshot: Snapshot) -> tuple[object, ...]:
        data = asdict(snapshot)
        row: list[object] = [float(data["ts"])]
        for name in SNAPSHOT_FIELDS:
            value = data[name]
            if name in BOOLEAN_FIELDS:
                row.append(None if value is None else int(value))
            else:
                row.append(value)
        return tuple(row)

    def _snapshot_from_row(self, row: Mapping[str, object]) -> Snapshot:
        kwargs: dict[str, object] = {}
        for name in SNAPSHOT_FIELDS:
            value = row[name]
            if name in BOOLEAN_FIELDS:
                kwargs[name] = None if value is None else bool(value)
            else:
                kwargs[name] = value
        return Snapshot(ts=float(row["ts"]), **kwargs)  # type: ignore[arg-type]
