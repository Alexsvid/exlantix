"""Вывод телеметрии в консоль (таблица, JSON, «живой» режим)."""

from __future__ import annotations

import json
from typing import Any

from .telemetry import Telemetry
from .util import deep_get, find_value

try:  # необязательная зависимость
    from rich.console import Console
    from rich.table import Table

    _CONSOLE = Console()
except Exception:  # pragma: no cover - rich не установлен
    _CONSOLE = None
    Table = None  # type: ignore[assignment]


def _yes_no(value: bool | None) -> str:
    if value is None:
        return "—"
    return "да" if value else "нет"


def _open_closed(value: bool | None) -> str:
    if value is None:
        return "—"
    return "открыто" if value else "закрыто"


def format_vehicle(vehicle: dict[str, Any]) -> str:
    vin = str(deep_get(vehicle, "vin", "VIN", default="")) or "?"
    name = find_value(vehicle, "nickname", "vehicleName", "nickName", "carName")
    model = find_value(vehicle, "vehicleModel", "modelName", "seriesName", "model")
    title = name or model or "EXLANTIX ET"
    return f"{title}  VIN {vin}"


def print_vehicles(vehicles: list[dict[str, Any]]) -> None:
    if not vehicles:
        print("Автомобили не найдены.")
        return
    if _CONSOLE is not None:
        table = Table(title="Автомобили EXLANTIX (ESTEO)")
        table.add_column("VIN")
        table.add_column("Название")
        table.add_column("Модель")
        for vehicle in vehicles:
            table.add_row(
                str(deep_get(vehicle, "vin", "VIN", default="—")),
                str(
                    find_value(vehicle, "nickname", "vehicleName", "carName") or "—"
                ),
                str(
                    find_value(
                        vehicle,
                        "vehicleModel",
                        "modelName",
                        "seriesName",
                        "model",
                    )
                    or "—"
                ),
            )
        _CONSOLE.print(table)
        return

    print(f"{'VIN':<20} {'Название':<20} Модель")
    for vehicle in vehicles:
        print(
            f"{str(deep_get(vehicle, 'vin', 'VIN', default='—')):<20} "
            f"{str(find_value(vehicle, 'nickname', 'vehicleName', 'carName') or '—'):<20} "
            f"{find_value(vehicle, 'vehicleModel', 'modelName', 'seriesName', 'model') or '—'}"
        )


def status_rows(telemetry: Telemetry) -> list[tuple[str, str]]:
    rows: list[tuple[str, str]] = [
        ("Заряд ВВ-батареи", _pct(telemetry.battery_percent)),
        ("Остаток энергии", _kwh(telemetry.battery_kwh)),
        ("Запас хода (EV)", _km(telemetry.range_km)),
        ("Запас хода на топливе", _km(telemetry.fuel_range_km)),
        ("Общий запас хода", _km(telemetry.total_range_km)),
        ("Пробег", _km(telemetry.odometer_km)),
        ("Зарядка", _yes_no(telemetry.charging)),
        ("Кабель подключён", _yes_no(telemetry.plugged)),
        ("Мощность зарядки", _kw(telemetry.charging_power_kw)),
        ("Осталось заряжаться", _min(telemetry.charge_remaining_min)),
        ("Температура в салоне", _c(telemetry.inside_temp_c)),
        ("Температура за бортом", _c(telemetry.outside_temp_c)),
        ("Скорость", _kmh(telemetry.speed_kmh)),
        ("Топливо", _pct(telemetry.fuel_percent)),
        ("Напряжение 12В", _v(telemetry.battery_12v)),
        ("Центральный замок", _locked(telemetry.locked)),
        ("Багажник", _open_closed(telemetry.trunk_open)),
        ("Капот", _open_closed(telemetry.hood_open)),
        ("На связи", _yes_no(telemetry.online)),
        ("Координаты", _coords(telemetry)),
        ("Адрес", telemetry.address or "—"),
    ]

    door_labels = {
        "front_left": "передняя левая",
        "front_right": "передняя правая",
        "rear_left": "задняя левая",
        "rear_right": "задняя правая",
    }
    opened = [
        f"{door_labels[key]} — открыто"
        for key, value in telemetry.doors.items()
        if value is True
    ]
    rows.append(("Открытые двери", ", ".join(opened) if opened else "нет"))

    window_labels = {
        "front_left": "водителя",
        "front_right": "пассажира",
        "rear_left": "заднее левое",
        "rear_right": "заднее правое",
    }
    windows = [
        f"{window_labels[key]} — открыто"
        for key, value in telemetry.windows.items()
        if value is True
    ]
    rows.append(("Открытые окна", ", ".join(windows) if windows else "нет"))

    tire_labels = {
        "front_left": "ПЛ",
        "front_right": "ПП",
        "rear_left": "ЗЛ",
        "rear_right": "ЗП",
    }
    tires = [
        f"{tire_labels[key]} {value:g}"
        for key, value in telemetry.tires.items()
        if value is not None
    ]
    rows.append(("Давление шин", ", ".join(tires) if tires else "—"))

    return rows


def print_status(telemetry: Telemetry) -> None:
    title = telemetry.name or telemetry.model or "EXLANTIX ET"
    print(f"\n{title}  VIN {telemetry.vin}")
    print(f"Источник: {telemetry.source}, обновлено: {telemetry.updated_at}\n")
    for label, value in status_rows(telemetry):
        print(f"  {label:<24} {value}")
    print()


def to_json(telemetry: Telemetry, *, indent: int | None = 2) -> str:
    return json.dumps(telemetry.to_dict(), ensure_ascii=False, indent=indent)


def print_json(telemetry: Telemetry, *, indent: int | None = 2) -> None:
    print(to_json(telemetry, indent=indent))


def _pct(value: float | None) -> str:
    return "—" if value is None else f"{value:g}%"


def _km(value: float | None) -> str:
    return "—" if value is None else f"{value:g} км"


def _kwh(value: float | None) -> str:
    return "—" if value is None else f"{value:g} кВт·ч"


def _kw(value: float | None) -> str:
    return "—" if value is None else f"{value:g} кВт"


def _min(value: float | None) -> str:
    return "—" if value is None else f"{value:g} мин"


def _c(value: float | None) -> str:
    return "—" if value is None else f"{value:g} °C"


def _kmh(value: float | None) -> str:
    return "—" if value is None else f"{value:g} км/ч"


def _v(value: float | None) -> str:
    return "—" if value is None else f"{value:g} В"


def _locked(value: bool | None) -> str:
    if value is None:
        return "—"
    return "закрыт" if value else "открыт"


def _coords(telemetry: Telemetry) -> str:
    if telemetry.latitude is None or telemetry.longitude is None:
        return "—"
    return f"{telemetry.latitude:.6f}, {telemetry.longitude:.6f}"
