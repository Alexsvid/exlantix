import io
import json
import urllib.error
from datetime import UTC, datetime
from typing import Self

import pytest

from collector.ha_client import (
    HaClient,
    HaClientError,
    format_utc,
    parse_boolean_state,
    parse_ha_timestamp,
    parse_history_response,
    parse_numeric_state,
    snapshots_from_events,
)
from collector.models import StateEvent


def test_timestamp_and_state_parsers() -> None:
    assert parse_ha_timestamp("2026-01-15T08:00:00Z") == datetime(
        2026, 1, 15, 8, 0, tzinfo=UTC
    ).timestamp()
    assert parse_ha_timestamp("2026-01-15T11:00:00+03:00") == datetime(
        2026, 1, 15, 8, 0, tzinfo=UTC
    ).timestamp()
    assert format_utc(datetime(2026, 1, 15, 8, 0, tzinfo=UTC).timestamp()) == (
        "2026-01-15T08:00:00Z"
    )
    assert parse_numeric_state("12.5") == 12.5
    assert parse_numeric_state("unavailable") is None
    assert parse_boolean_state("on") is True
    assert parse_boolean_state("off") is False
    assert parse_boolean_state("maybe") is None


class _FakeResponse:
    def __init__(self, payload: bytes) -> None:
        self._payload = payload

    def read(self) -> bytes:
        return self._payload

    def __enter__(self) -> Self:
        return self

    def __exit__(self, *exc_info: object) -> None:
        return None


def test_client_requests_history_and_parses_events() -> None:
    payload = json.dumps(
        [
            [
                {
                    "entity_id": "sensor.car_odometer",
                    "state": "1000.5",
                    "last_changed": "2026-01-15T08:00:00+00:00",
                    "last_updated": "2026-01-15T08:00:00+00:00",
                }
            ],
            [
                {
                    "entity_id": "binary_sensor.car_engine_running",
                    "state": "on",
                    "last_changed": "2026-01-15T08:05:00+00:00",
                }
            ],
        ]
    ).encode()

    captured: dict[str, object] = {}

    def opener(request, timeout: float) -> _FakeResponse:
        captured["url"] = request.full_url
        captured["auth"] = request.headers.get("Authorization")
        captured["timeout"] = timeout
        return _FakeResponse(payload)

    client = HaClient(
        "http://ha:8123/",
        "secret-token",
        timeout=7.5,
        opener=opener,
    )
    start = datetime(2026, 1, 15, 7, 0, tzinfo=UTC).timestamp()
    end = datetime(2026, 1, 15, 8, 10, tzinfo=UTC).timestamp()
    events = client.get_history(
        ["sensor.car_odometer", "binary_sensor.car_engine_running"],
        start,
        end,
    )

    assert captured["auth"] == "Bearer secret-token"
    assert captured["timeout"] == 7.5
    assert "filter_entity_id=sensor.car_odometer%2Cbinary_sensor.car_engine_running" in str(
        captured["url"]
    )
    assert len(events) == 2
    assert events[0].state == "1000.5"
    assert events[1].ts == parse_ha_timestamp("2026-01-15T08:05:00+00:00")


def test_client_error_does_not_leak_token() -> None:
    def opener(request, timeout: float):
        raise urllib.error.HTTPError(
            request.full_url,
            401,
            "Unauthorized",
            None,
            io.BytesIO(b"invalid auth"),
        )

    client = HaClient("http://ha", "super-secret-token", opener=opener)
    with pytest.raises(HaClientError, match="401") as exc_info:
        client.get_history(["sensor.x"], 0, 1)
    assert "super-secret-token" not in str(exc_info.value)


def test_parse_history_falls_back_to_response_order() -> None:
    data = [
        [
            {
                "state": "10",
                "last_changed": "2026-01-15T08:00:00Z",
            }
        ]
    ]
    events = parse_history_response(data, ["sensor.expected"])
    assert events[0].entity_id == "sensor.expected"
    assert events[0].state == "10"


def test_snapshots_forward_fill_values() -> None:
    start = datetime(2026, 1, 15, 8, 0, tzinfo=UTC).timestamp()
    events = [
        StateEvent("sensor.car_odometer", start, "1000"),
        StateEvent("sensor.car_battery_level", start, "80"),
        StateEvent("binary_sensor.car_engine_running", start, "off"),
        StateEvent(
            "sensor.car_odometer",
            start + 300,
            "1004.5",
        ),
        StateEvent("binary_sensor.car_engine_running", start + 300, "on"),
        StateEvent("sensor.car_battery_level", start + 600, "unavailable"),
    ]
    entities = {
        "odometer_km": "sensor.car_odometer",
        "battery_percent": "sensor.car_battery_level",
        "engine_on": "binary_sensor.car_engine_running",
    }

    snapshots = snapshots_from_events(events, entities, start, start + 900)

    assert len(snapshots) == 4
    assert snapshots[0].odometer_km == 1000.0
    assert snapshots[0].engine_on is False
    assert snapshots[1].odometer_km == 1004.5
    assert snapshots[1].engine_on is True
    assert snapshots[2].odometer_km == 1004.5
    assert snapshots[3].battery_percent is None
    assert snapshots[3].odometer_km == 1004.5
