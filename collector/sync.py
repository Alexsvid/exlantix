"""Инкрементальная загрузка истории HA в локальное хранилище."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, datetime

from .config import CollectorConfig
from .ha_client import HaClient, snapshots_from_events
from .storage import CollectorStorage


@dataclass(frozen=True)
class SyncResult:
    start_ts: float
    end_ts: float
    fetched_events: int
    saved_snapshots: int
    cursor_updated: bool


def _to_ts(value: datetime | float, name: str) -> float:
    if isinstance(value, datetime):
        moment = value if value.tzinfo is not None else value.replace(tzinfo=UTC)
        return moment.astimezone(UTC).timestamp()
    if isinstance(value, (int, float)):
        return float(value)
    raise TypeError(f"{name} должен быть datetime или числом")


def sync_history(
    config: CollectorConfig,
    client: HaClient,
    storage: CollectorStorage,
    *,
    start: datetime | float | None = None,
    end: datetime | float | None = None,
    now: datetime | float | None = None,
) -> SyncResult:
    """Забрать историю сущностей и обновить снимки.

    Первый запуск берёт ``initial_backfill_hours`` до ``end``. Последующие —
    от сохранённого курсора. Перед запрошенным началом делается
    ``lookback_seconds``, чтобы первое значение на сетке было заполнено.
    """
    end_ts = _to_ts(end if end is not None else (now if now is not None else datetime.now(UTC)), "end")
    if start is not None:
        start_ts = _to_ts(start, "start")
    else:
        cursor = storage.get_last_sync_ts()
        start_ts = (
            cursor
            if cursor is not None
            else end_ts - config.initial_backfill_hours * 3600.0
        )

    if start_ts >= end_ts:
        return SyncResult(
            start_ts=start_ts,
            end_ts=end_ts,
            fetched_events=0,
            saved_snapshots=0,
            cursor_updated=False,
        )

    fetch_start_ts = max(0.0, start_ts - config.lookback_seconds)
    entities = config.resolved_entities()
    events = client.get_history(list(entities.values()), fetch_start_ts, end_ts)
    storage.insert_raw_states(events)

    snapshots = snapshots_from_events(
        events,
        entities,
        start_ts,
        end_ts,
        step_seconds=config.step_seconds,
    )
    saved = storage.upsert_snapshots(snapshots)

    # Пустой ответ при существующих сущностях маловероятен, но курсор лучше
    # не двигать, чтобы следующий запуск повторил окно.
    cursor_updated = bool(events)
    if cursor_updated:
        storage.set_last_sync_ts(end_ts)

    return SyncResult(
        start_ts=start_ts,
        end_ts=end_ts,
        fetched_events=len(events),
        saved_snapshots=saved,
        cursor_updated=cursor_updated,
    )
