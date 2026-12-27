"""CLI внешнего коллектора.

Запуск без сети: ``python -m collector simulate``.
Синхронизация: ``python -m collector sync --config collector.json``.
"""

from __future__ import annotations

import argparse
import json
import sys
from dataclasses import asdict
from datetime import UTC, datetime
from typing import Any

from .analytics import CollectorReport, calculate_report
from .config import CollectorConfig, ConfigError
from .ha_client import HaClient, HaClientError
from .simulator import simulate_short_trips
from .storage import CollectorStorage
from .sync import sync_history


def _parse_datetime_arg(value: str) -> datetime:
    moment = datetime.fromisoformat(value)
    if moment.tzinfo is None:
        moment = moment.replace(tzinfo=UTC)
    return moment.astimezone(UTC)


def _iso_utc(ts: float) -> str:
    return (
        datetime.fromtimestamp(ts, tz=UTC)
        .replace(microsecond=0)
        .isoformat()
        .replace("+00:00", "Z")
    )


def _report_to_dict(report: CollectorReport) -> dict[str, Any]:
    days: list[dict[str, Any]] = []
    for day in report.days:
        item = asdict(day)
        item.update(
            {
                "total_energy_kwh": day.total_energy_kwh,
                "driving_energy_kwh_per_100km": day.driving_energy_kwh_per_100km,
                "total_energy_kwh_per_100km": day.total_energy_kwh_per_100km,
                "driving_fuel_l_per_100km": day.driving_fuel_l_per_100km,
            }
        )
        days.append(item)

    trips: list[dict[str, Any]] = []
    for trip in report.trips:
        item = asdict(trip)
        item["start"] = _iso_utc(trip.start_ts)
        item["end"] = _iso_utc(trip.end_ts)
        item.update(
            {
                "driving_energy_kwh_per_100km": trip.driving_energy_kwh_per_100km,
                "driving_fuel_l_per_100km": trip.driving_fuel_l_per_100km,
            }
        )
        trips.append(item)
    return {"days": days, "trips": trips}


def _print_json(payload: Any) -> None:
    print(json.dumps(payload, ensure_ascii=False, indent=2, sort_keys=True))


def _print_report(report: CollectorReport) -> None:
    print(f"Дней в отчёте: {len(report.days)}, поездок: {len(report.trips)}")
    if report.days:
        print("\nПо дням:")
        for day in report.days:
            temp = "-" if day.outside_temp_avg_c is None else f"{day.outside_temp_avg_c:.1f} °C"
            print(
                f"  {day.date}: поездок {day.trips}, пробег {day.distance_km:.1f} км, "
                f"энергия в движении {day.driving_energy_kwh:.2f} kWh, "
                f"на стоянке {day.parked_energy_kwh:.2f} kWh "
                f"(климат {day.parked_climate_energy_kwh:.2f} kWh), "
                f"топливо {day.driving_fuel_l:.2f} L, зарядка {day.charged_energy_kwh:.2f} kWh, "
                f"улица {temp}"
            )
    if report.trips:
        print("\nПоездки:")
        for trip in report.trips:
            speed = "-" if trip.average_speed_kmh is None else f"{trip.average_speed_kmh:.0f} км/ч"
            print(
                f"  {_iso_utc(trip.start_ts)}…{_iso_utc(trip.end_ts)}: "
                f"{trip.distance_km:.1f} км, {trip.duration_min:.0f} мин, {speed}, "
                f"энергия {trip.driving_energy_kwh:.2f} kWh, "
                f"топливо {trip.driving_fuel_l:.2f} L, "
                f"климат {'да' if trip.climate_used else 'нет'}, "
                f"ДВС {'да' if trip.engine_used else 'нет'}"
            )


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="collector",
        description="Коллектор истории Home Assistant для Exlantix ET",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    sync_parser = subparsers.add_parser("sync", help="забрать историю HA в SQLite")
    sync_parser.add_argument("--config", required=True, help="путь к JSON-конфигу")
    sync_parser.add_argument("--start", help="начало окна, ISO-8601 (по умолчанию курсор)")
    sync_parser.add_argument("--end", help="конец окна, ISO-8601 (по умолчанию сейчас)")

    report_parser = subparsers.add_parser("report", help="отчёт по сохранённым снимкам")
    report_parser.add_argument("--config", required=True, help="путь к JSON-конфигу")
    report_parser.add_argument("--json", action="store_true", help="вывести JSON")
    report_parser.add_argument("--start", help="начало отчёта, ISO-8601")
    report_parser.add_argument("--end", help="конец отчёта, ISO-8601")

    simulate_parser = subparsers.add_parser(
        "simulate",
        help="проверить сегментацию на сценарии коротких поездок",
    )
    simulate_parser.add_argument("--days", type=int, default=1, help="сколько дней генерировать")
    simulate_parser.add_argument(
        "--start",
        default="2026-01-15T00:00:00+00:00",
        help="начало сценария, ISO-8601",
    )
    simulate_parser.add_argument(
        "--outside-temp-c",
        type=float,
        default=-5.0,
        help="температура за бортом",
    )
    simulate_parser.add_argument("--json", action="store_true", help="вывести JSON")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = _build_parser()
    args = parser.parse_args(argv)

    try:
        if args.command == "sync":
            config = CollectorConfig.from_file(args.config)
            token = config.resolve_token()
            client = HaClient(
                config.ha_url,
                token,
                timeout=config.timeout_seconds,
            )
            storage = CollectorStorage(config.db_path)
            try:
                result = sync_history(
                    config,
                    client,
                    storage,
                    start=_parse_datetime_arg(args.start) if args.start else None,
                    end=_parse_datetime_arg(args.end) if args.end else None,
                )
            finally:
                storage.close()
            print(
                f"Готово: событий {result.fetched_events}, снимков {result.saved_snapshots}, "
                f"окно {_iso_utc(result.start_ts)}…{_iso_utc(result.end_ts)}, "
                f"курсор {'обновлён' if result.cursor_updated else 'не обновлён'}"
            )
            return 0

        if args.command == "report":
            config = CollectorConfig.from_file(args.config)
            storage = CollectorStorage(config.db_path)
            try:
                start_ts = _parse_datetime_arg(args.start).timestamp() if args.start else None
                end_ts = _parse_datetime_arg(args.end).timestamp() if args.end else None
                snapshots = storage.get_snapshots(start_ts, end_ts)
            finally:
                storage.close()
            report = calculate_report(
                snapshots,
                battery_capacity_kwh=config.battery_capacity_kwh,
                fuel_tank_capacity_l=config.fuel_tank_capacity_l,
                merge_gap_seconds=config.merge_gap_seconds,
                max_interval_seconds=config.max_interval_seconds,
            )
            if args.json:
                _print_json(_report_to_dict(report))
            else:
                _print_report(report)
            return 0

        if args.command == "simulate":
            start = _parse_datetime_arg(args.start)
            simulation = simulate_short_trips(
                days=args.days,
                start=start,
                outside_temp_c=args.outside_temp_c,
            )
            report = calculate_report(simulation.snapshots)
            if args.json:
                payload = {
                    "scenario": {
                        "days": args.days,
                        "start": _iso_utc(start.timestamp()),
                        "outside_temp_c": simulation.outside_temp_c,
                        "expected_trips": [
                            {
                                "start": _iso_utc(trip.start_ts),
                                "end": _iso_utc(trip.end_ts),
                                "distance_km": trip.distance_km,
                                "engine_on": trip.engine_on,
                            }
                            for trip in simulation.expected_trips
                        ],
                    },
                    "report": _report_to_dict(report),
                }
                _print_json(payload)
            else:
                print(
                    f"Сценарий: {args.days} д., {simulation.outside_temp_c:.1f} °C, "
                    f"ожидается поездок {len(simulation.expected_trips)}"
                )
                _print_report(report)
            return 0
    except (ConfigError, HaClientError, ValueError) as err:
        print(f"Ошибка: {err}", file=sys.stderr)
        return 2

    parser.error(f"неизвестная команда: {args.command}")
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
