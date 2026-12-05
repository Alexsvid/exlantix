"""Нормализация телеметрии ESTEO / Chery IOV.

Поля соответствуют ``CVVehicleState`` из Chery IOV SDK (все значения —
строки). Например: ``frontLeftDoor="1"`` (открыто), ``chargeState="1"``
(идёт зарядка), ``lFrontTyre="2.4"``.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from typing import Any

from .util import as_float, find_value

#: Где в ответе BFF может лежать вложенное состояние автомобиля.
_STATE_KEYS = (
    "realtime",
    "vehicleState",
    "vehicleStatus",
    "telemetry",
    "vehicleData",
    "state",
    "status",
)


def flag(value: Any) -> bool | None:
    """Chery IOV: ``"1"`` — включено/открыто, ``"0"`` — выключено/закрыто."""
    if value is None or isinstance(value, (dict, list)):
        return None
    if isinstance(value, bool):
        return value
    text = str(value).strip().lower()
    if text in {"1", "true", "on", "yes", "open", "opened", "unlocked", "charging"}:
        return True
    if text in {"0", "false", "off", "no", "close", "closed", "locked", "idle"}:
        return False
    return None


def extract_state(data: dict[str, Any]) -> dict[str, Any]:
    """Развернуть вложенное состояние автомобиля в плоский словарь."""
    if not isinstance(data, dict):
        return {}
    merged: dict[str, Any] = dict(data)
    for key in _STATE_KEYS:
        value = data.get(key)
        if isinstance(value, dict):
            merged.update(value)
    nested = data.get("data")
    if isinstance(nested, dict):
        merged.update({k: v for k, v in nested.items() if not isinstance(v, dict)})
        for key in _STATE_KEYS:
            value = nested.get(key)
            if isinstance(value, dict):
                merged.update(value)
    return merged


@dataclass
class Telemetry:
    vin: str
    source: str = "unknown"
    name: str | None = None
    model: str | None = None

    battery_percent: float | None = None
    battery_kwh: float | None = None
    battery_capacity_kwh: float | None = None
    range_km: float | None = None
    fuel_range_km: float | None = None
    total_range_km: float | None = None
    odometer_km: float | None = None

    charging: bool | None = None
    plugged: bool | None = None
    charging_power_kw: float | None = None
    charge_remaining_min: float | None = None

    inside_temp_c: float | None = None
    outside_temp_c: float | None = None
    speed_kmh: float | None = None
    fuel_percent: float | None = None
    battery_12v: float | None = None

    locked: bool | None = None
    trunk_open: bool | None = None
    hood_open: bool | None = None
    online: bool | None = None

    latitude: float | None = None
    longitude: float | None = None
    address: str | None = None

    doors: dict[str, bool | None] = field(default_factory=dict)
    windows: dict[str, bool | None] = field(default_factory=dict)
    tires: dict[str, float | None] = field(default_factory=dict)
    tire_unit: str | None = None

    updated_at: str = ""
    raw_keys: int = 0

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _coord(value: Any, limit: float) -> float | None:
    number = as_float(value)
    if number is None or abs(number) > limit:
        return None
    return number


def _window_open(value: Any) -> bool | None:
    """0 — закрыто, 1 — вентиляция, 3 — открыто."""
    number = as_float(value)
    if number is None:
        return flag(value)
    return number != 0


def _battery_percent(
    state: dict[str, Any], battery_kwh: float | None, capacity_kwh: float
) -> float | None:
    direct = as_float(
        find_value(
            state,
            "soc",
            "batterySoc",
            "evBatterySoc",
            "socPercent",
            "batteryPercent",
            "bmsSoc",
            # Chery IOV: ``dumpEnergy`` — это SOC в процентах (в приложении
            # выводится с единицей «%»), а не остаток энергии в кВт·ч.
            "dumpEnergy",
            "remainingBattery",
        )
    )
    if direct is not None:
        return direct
    if battery_kwh is not None and capacity_kwh > 0:
        return round(min(100.0, max(0.0, battery_kwh / capacity_kwh * 100.0)), 1)
    return None


def from_raw(
    vin: str,
    data: dict[str, Any],
    *,
    source: str = "bff",
    name: str | None = None,
    model: str | None = None,
    capacity_kwh: float = 0.0,
) -> Telemetry:
    """Собрать :class:`Telemetry` из ответа BFF."""
    state = extract_state(data)

    capacity = capacity_kwh or 0.0
    direct_kwh = as_float(
        find_value(state, "remainingBatteryKwh", "batteryKwh", "remainingKwh")
    )
    battery_percent = _battery_percent(state, direct_kwh, capacity)
    battery_kwh = direct_kwh
    if battery_kwh is None and battery_percent is not None and capacity > 0:
        battery_kwh = round(battery_percent / 100.0 * capacity, 1)

    charge_state = find_value(state, "chargeState", "chargeStatus")
    charging = None
    if charge_state is not None:
        number = as_float(charge_state)
        charging = number == 1 if number is not None else None

    charging_power = as_float(find_value(state, "chargingPower"))
    if charging_power is None and charging:
        voltage = as_float(find_value(state, "totalVoltage"))
        current = as_float(find_value(state, "totalCurrent"))
        if voltage is not None and current is not None:
            charging_power = round(abs(voltage * current) / 1000.0, 1)

    # Chery IOV: ``mileageSurplus`` — запас хода на топливе (remainingFuelRange),
    # ``dynamicCombinedRange`` — общий запас (топливо + электро).
    ev_range = as_float(
        find_value(
            state,
            "dynamicPureElectricRange",
            "pureElectricRange",
            "evRange",
            "remainingElectricRange",
        )
    )
    fuel_range = as_float(
        find_value(
            state,
            "mileageSurplus",
            "remainingFuelRange",
            "wltcMileageSurplus",
        )
    )
    total_range = as_float(
        find_value(
            state,
            "dynamicCombinedRange",
            "wltcCombinedRange",
            "cruiseRange",
        )
    )
    if total_range is None and ev_range is not None and fuel_range is not None:
        total_range = ev_range + fuel_range

    telemetry = Telemetry(
        vin=vin,
        source=source,
        name=name
        or _text(find_value(state, "nickname", "vehicleName", "carName", "nickName")),
        model=model
        or _text(find_value(state, "vehicleModel", "modelName", "seriesName")),
        battery_kwh=battery_kwh,
        battery_capacity_kwh=capacity or None,
        battery_percent=battery_percent,
        range_km=ev_range,
        fuel_range_km=fuel_range,
        total_range_km=total_range,
        odometer_km=as_float(find_value(state, "odometer", "mileage")),
        charging=charging,
        plugged=flag(
            find_value(state, "chargeGunState", "chargeGun", "fastChargingGunStatus")
        ),
        charging_power_kw=charging_power,
        charge_remaining_min=as_float(
            find_value(state, "remainChargeTime", "remainingChargeTime")
        ),
        inside_temp_c=as_float(find_value(state, "inCarTemperature")),
        outside_temp_c=as_float(
            find_value(state, "outsideTemp", "outCarTemperature", "outsideTemperature")
        ),
        speed_kmh=as_float(find_value(state, "vehicleSpeed", "speed", "gpsSpeed")),
        fuel_percent=as_float(find_value(state, "oilSurplus", "fuelPercent")),
        battery_12v=as_float(find_value(state, "batteryVoltage", "lowVoltage")),
        trunk_open=flag(find_value(state, "trunkDoor", "frontTrunk")),
        hood_open=flag(find_value(state, "hood")),
        online=flag(find_value(state, "onlineStatus", "isOnline")),
        latitude=_coord(find_value(state, "lat", "latitude"), 90),
        longitude=_coord(find_value(state, "lon", "lng", "longitude"), 180),
        address=_text(find_value(state, "address", "addr", "poiName")),
        tire_unit=_text(find_value(state, "tirePressureUnit")),
        updated_at=_iso_time(find_value(state, "time", "resultTime")),
        raw_keys=len(state),
    )

    # ``doorLock="1"`` в Chery IOV означает «разблокировано».
    unlocked = flag(find_value(state, "doorLock"))
    telemetry.locked = None if unlocked is None else not unlocked

    telemetry.doors = {
        "front_left": flag(find_value(state, "frontLeftDoor")),
        "front_right": flag(find_value(state, "frontRightDoor")),
        "rear_left": flag(find_value(state, "backLeftDoor")),
        "rear_right": flag(find_value(state, "backRightDoor")),
    }
    telemetry.windows = {
        "front_left": _window_open(find_value(state, "frontLeftWindowState")),
        "front_right": _window_open(find_value(state, "frontRightWindowState")),
        "rear_left": _window_open(find_value(state, "backLeftWindowState")),
        "rear_right": _window_open(find_value(state, "backRightWindowState")),
    }
    telemetry.tires = {
        "front_left": as_float(find_value(state, "lFrontTyre")),
        "front_right": as_float(find_value(state, "rFrontTyre")),
        "rear_left": as_float(find_value(state, "lRearTyre")),
        "rear_right": as_float(find_value(state, "rRearTyre")),
    }
    return telemetry


def _text(value: Any) -> str | None:
    if value is None or isinstance(value, (dict, list)):
        return None
    text = str(value).strip()
    return text or None


def _iso_time(value: Any) -> str:
    """Время обновления: TSP отдаёт epoch в миллисекундах."""
    number = as_float(value)
    if number is None:
        return datetime.now(timezone.utc).isoformat(timespec="seconds")
    if number > 1e12:
        number /= 1000.0
    try:
        return datetime.fromtimestamp(number, timezone.utc).isoformat(
            timespec="seconds"
        )
    except (OverflowError, OSError, ValueError):
        return datetime.now(timezone.utc).isoformat(timespec="seconds")
