"""Клиент REST API Home Assistant и нормализация истории в снимки."""

from __future__ import annotations

import bisect
import json
import math
import urllib.error
import urllib.parse
import urllib.request
from collections import defaultdict
from collections.abc import Callable, Mapping, Sequence
from datetime import UTC, datetime
from typing import Any

from .models import BOOLEAN_FIELDS, NUMERIC_FIELDS, SNAPSHOT_FIELDS, Snapshot, StateEvent


class HaClientError(RuntimeError):
    """Ошибка обращения к Home Assistant REST API."""


def format_utc(ts: float) -> str:
    """ISO-8601 UTC без микросекунд, пригодный для HA API."""
    return (
        datetime.fromtimestamp(ts, tz=UTC)
        .replace(microsecond=0)
        .isoformat()
        .replace("+00:00", "Z")
    )


def parse_ha_timestamp(value: str) -> float:
    """Разобрать время HA (ISO-8601 с Z или смещением) в epoch секунды UTC."""
    text = str(value).strip()
    if not text:
        raise ValueError("пустое время")
    if text.endswith("Z"):
        text = text[:-1] + "+00:00"
    moment = datetime.fromisoformat(text)
    if moment.tzinfo is None:
        moment = moment.replace(tzinfo=UTC)
    return moment.astimezone(UTC).timestamp()


def _is_unavailable(state: Any) -> bool:
    return str(state).strip().lower() in {"", "unknown", "unavailable", "none", "null"}


def parse_numeric_state(state: Any) -> float | None:
    if state is None or _is_unavailable(state):
        return None
    try:
        value = float(str(state).strip())
    except (TypeError, ValueError):
        return None
    if not math.isfinite(value):
        return None
    return value


def parse_boolean_state(state: Any) -> bool | None:
    if state is None:
        return None
    text = str(state).strip().lower()
    if text in {"on", "true", "1", "yes"}:
        return True
    if text in {"off", "false", "0", "no"}:
        return False
    return None


def parse_field_state(field_name: str, state: Any) -> float | bool | None:
    if field_name in BOOLEAN_FIELDS:
        return parse_boolean_state(state)
    if field_name in NUMERIC_FIELDS:
        return parse_numeric_state(state)
    return None


Opener = Callable[..., Any]


class HaClient:
    """Минимальный синхронный клиент HA REST API.

    Токен передаётся в конструктор и никогда не попадает в сообщения
    об ошибках/логи.
    """

    def __init__(
        self,
        base_url: str,
        token: str,
        *,
        timeout: float = 30.0,
        opener: Opener | None = None,
    ) -> None:
        url = base_url.strip().rstrip("/")
        if not url.startswith(("http://", "https://")):
            raise ValueError("base_url должен начинаться с http:// или https://")
        if not token.strip():
            raise ValueError("токен HA не задан")
        self.base_url = url
        self._token = token.strip()
        self.timeout = timeout
        self._opener: Opener = opener or urllib.request.urlopen

    def _get_json(self, path: str, params: Mapping[str, str] | None = None) -> Any:
        url = self.base_url + path
        if params:
            url += "?" + urllib.parse.urlencode(params)
        request = urllib.request.Request(
            url,
            headers={
                "Authorization": f"Bearer {self._token}",
                "Accept": "application/json",
            },
        )
        try:
            with self._opener(request, timeout=self.timeout) as response:
                payload = response.read()
        except urllib.error.HTTPError as err:
            detail = ""
            try:
                detail = err.read(200).decode("utf-8", "replace").strip()
            except Exception:  # noqa: BLE001 - диагностика не должна ломать ошибку
                detail = ""
            suffix = f": {detail}" if detail else ""
            raise HaClientError(f"Home Assistant API вернул HTTP {err.code}{suffix}") from err
        except urllib.error.URLError as err:
            raise HaClientError(f"Не удалось подключиться к Home Assistant: {err.reason}") from err
        except OSError as err:
            raise HaClientError(f"Сетевая ошибка при запросе к Home Assistant: {err}") from err

        try:
            return json.loads(payload.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError) as err:
            raise HaClientError("Home Assistant вернул некорректный JSON") from err

    def get_history(
        self,
        entity_ids: Sequence[str],
        start_ts: float,
        end_ts: float,
    ) -> list[StateEvent]:
        """Забрать историю состояний сущностей за [start_ts, end_ts]."""
        unique_ids = list(dict.fromkeys(entity_ids))
        if not unique_ids or end_ts <= start_ts:
            return []
        params = {
            "filter_entity_id": ",".join(unique_ids),
            "end_time": format_utc(end_ts),
            "significant_changes_only": "0",
            "no_attributes": "1",
        }
        path = "/api/history/period/" + urllib.parse.quote(format_utc(start_ts), safe="")
        data = self._get_json(path, params)
        return parse_history_response(data, unique_ids)


def parse_history_response(
    data: Any,
    expected_entity_ids: Sequence[str] = (),
) -> list[StateEvent]:
    """Разобрать ответ ``/api/history/period`` в список событий."""
    if not isinstance(data, list):
        raise HaClientError("Home Assistant вернул неожиданный формат истории")

    events: list[StateEvent] = []
    for index, entity_states in enumerate(data):
        if not isinstance(entity_states, list):
            continue
        fallback_id = expected_entity_ids[index] if index < len(expected_entity_ids) else None
        for item in entity_states:
            if not isinstance(item, dict):
                continue
            entity_id = item.get("entity_id") or fallback_id
            if not entity_id:
                continue
            state = item.get("state")
            if state is None:
                continue
            raw_ts = item.get("last_changed") or item.get("last_updated")
            if not raw_ts:
                continue
            try:
                ts = parse_ha_timestamp(str(raw_ts))
            except ValueError:
                continue
            attributes = item.get("attributes")
            events.append(
                StateEvent(
                    entity_id=str(entity_id),
                    ts=ts,
                    state=str(state),
                    attributes=attributes if isinstance(attributes, dict) else None,
                )
            )

    # Сохраняем порядок ответа, убирая точные дубли (entity_id, ts);
    # при дубле остаётся последнее состояние.
    deduped: list[StateEvent] = []
    seen: dict[tuple[str, float], int] = {}
    for event in events:
        key = (event.entity_id, event.ts)
        if key in seen:
            deduped[seen[key]] = event
        else:
            seen[key] = len(deduped)
            deduped.append(event)
    return deduped


def snapshots_from_events(
    events: Sequence[StateEvent],
    entities: Mapping[str, str],
    start_ts: float,
    end_ts: float,
    *,
    step_seconds: int = 300,
) -> list[Snapshot]:
    """Собрать равномерные 5-минутные снимки из разреженной истории HA.

    Значения сущностей переносятся вперёд до следующего изменения. Если у
    сущности ещё не было события или она ``unknown``/``unavailable``, поле
    остаётся ``None``.
    """
    if step_seconds <= 0:
        raise ValueError("step_seconds должен быть положительным")
    if end_ts < start_ts:
        return []

    entity_to_field: dict[str, str] = {}
    for field_name, entity_id in entities.items():
        if field_name not in SNAPSHOT_FIELDS:
            raise ValueError(f"Неизвестное поле снимка: {field_name}")
        entity_to_field[entity_id] = field_name

    per_field: dict[str, tuple[list[float], list[float | bool | None]]] = {}
    grouped: dict[str, list[StateEvent]] = defaultdict(list)
    for event in events:
        if event.entity_id in entity_to_field:
            grouped[event.entity_id].append(event)

    for field_name, entity_id in entities.items():
        field_events = sorted(grouped.get(entity_id, ()), key=lambda item: item.ts)
        times: list[float] = []
        values: list[float | bool | None] = []
        for event in field_events:
            parsed = parse_field_state(field_name, event.state)
            if times and times[-1] == event.ts:
                values[-1] = parsed
            else:
                times.append(event.ts)
                values.append(parsed)
        per_field[field_name] = (times, values)

    first_grid = math.ceil(start_ts / step_seconds) * step_seconds
    last_grid = math.floor(end_ts / step_seconds) * step_seconds
    if first_grid > last_grid:
        return []

    snapshots: list[Snapshot] = []
    grid_ts = first_grid
    while grid_ts <= last_grid:
        values_by_field: dict[str, float | bool | None] = {}
        any_value = False
        for field_name in SNAPSHOT_FIELDS:
            if field_name not in entities:
                values_by_field[field_name] = None
                continue
            times, values = per_field[field_name]
            index = bisect.bisect_right(times, float(grid_ts)) - 1
            if index < 0:
                values_by_field[field_name] = None
                continue
            value = values[index]
            values_by_field[field_name] = value
            if value is not None:
                any_value = True
        if any_value:
            snapshots.append(Snapshot(ts=float(grid_ts), **values_by_field))
        grid_ts += step_seconds
    return snapshots
