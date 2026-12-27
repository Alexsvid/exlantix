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

    # Двигатель и климат
    engine_on: bool | None = None
    climate_on: bool | None = None
    climate_mode: float | None = None
    climate_fan_speed: float | None = None
    climate_set_temp_left_c: float | None = None
    climate_set_temp_right_c: float | None = None
    climate_auto: bool | None = None
    rear_climate_auto: bool | None = None
    climate_airflow_mode: float | None = None
    climate_dual_zone: bool | None = None
    air_quality: float | None = None
    air_purification: bool | None = None

    # Обогрев и вентиляция
    seat_heat_driver: float | None = None
    seat_heat_passenger: float | None = None
    seat_heat_rear_left: float | None = None
    seat_heat_rear_middle: float | None = None
    seat_heat_rear_right: float | None = None
    seat_vent_driver: float | None = None
    seat_vent_passenger: float | None = None
    seat_vent_rear_left: float | None = None
    seat_vent_rear_middle: float | None = None
    seat_vent_rear_right: float | None = None
    steering_wheel_heating: bool | None = None
    steering_wheel_heat_level: float | None = None
    windshield_heating: bool | None = None
    front_defrost: bool | None = None
    rear_defrost: bool | None = None
    side_mirror_heating_level: float | None = None
    battery_heating_status: float | None = None
    battery_preheating_status: float | None = None
    rapid_heating_status: float | None = None
    rapid_cooling_status: float | None = None

    # Бортовой компьютер
    average_speed_kmh: float | None = None
    average_fuel: float | None = None
    average_fuel_unit: str | None = None
    average_fuel_l_per_100km: float | None = None
    instant_fuel_consumption: float | None = None
    instant_fuel_consumption_unit: str | None = None
    instant_fuel_l_per_100km: float | None = None
    average_energy_wh_km: float | None = None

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
    tire_temps_c: dict[str, float | None] = field(default_factory=dict)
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


def _fuel_l_per_100km(
    value: Any, unit: Any, km_per_l: Any = None
) -> float | None:
    """Привести расход топлива TSP к л/100 км.

    TSP отдаёт значение в единицах из ``*Unit``, а рядом дублирует его в
    км/л. Если единица не распознана, считаем, что это л/100 км (типично
    для РФ), но при наличии км/л пересчитываем из него.
    """
    number = as_float(value)
    unit_text = (_text(unit) or "").lower().replace(" ", "")
    if "km/l" in unit_text and number is not None and number > 0:
        return round(100.0 / number, 1)
    if "mpg" in unit_text and number is not None and number > 0:
        return round(235.215 / number, 1)
    if number is not None and ("100" in unit_text or "l/100" in unit_text):
        return number
    kml = as_float(km_per_l)
    if kml is not None and kml > 0:
        return round(100.0 / kml, 1)
    return number


def _average_energy_wh_km(state: dict[str, Any]) -> float | None:
    """Средний расход электроэнергии в Вт·ч/км."""
    direct = as_float(find_value(state, "avgHkPowerWhkm"))
    if direct is not None:
        return direct
    wh_50km = as_float(find_value(state, "avgHkPowerWh50km"))
    if wh_50km is not None:
        return round(wh_50km / 50.0, 1)
    kwh_50km = as_float(find_value(state, "avgHkPowerKwh50km"))
    if kwh_50km is not None:
        return round(kwh_50km * 1000.0 / 50.0, 1)
    return None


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

    average_fuel = as_float(find_value(state, "averageFuel"))
    average_fuel_unit = _text(find_value(state, "averageFuelUnit"))
    instant_fuel = as_float(find_value(state, "insFuelConsum"))
    instant_fuel_unit = _text(find_value(state, "insFuelConsumUnit"))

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
        engine_on=flag(find_value(state, "engineState")),
        climate_on=flag(find_value(state, "frontHVACState")),
        climate_mode=as_float(find_value(state, "frontHvacMode")),
        climate_fan_speed=as_float(find_value(state, "frontHVACSpeed")),
        climate_set_temp_left_c=as_float(find_value(state, "frontSetTempLeft")),
        climate_set_temp_right_c=as_float(find_value(state, "frontSetTempRight")),
        climate_auto=flag(find_value(state, "frontAutoState")),
        rear_climate_auto=flag(find_value(state, "backAutoState")),
        climate_airflow_mode=as_float(find_value(state, "ventsMode")),
        climate_dual_zone=flag(find_value(state, "hvacDualMode")),
        air_quality=as_float(find_value(state, "airQuality")),
        air_purification=flag(find_value(state, "airPurification")),
        seat_heat_driver=as_float(find_value(state, "dSeatHeatingState")),
        seat_heat_passenger=as_float(find_value(state, "pSeatHeatingState")),
        seat_heat_rear_left=as_float(find_value(state, "lSeatHeatingState2")),
        seat_heat_rear_middle=as_float(find_value(state, "mSeatHeatingState2")),
        seat_heat_rear_right=as_float(find_value(state, "rSeatHeatingState2")),
        seat_vent_driver=as_float(find_value(state, "dSeatVentilateState")),
        seat_vent_passenger=as_float(find_value(state, "pSeatVentilateState")),
        seat_vent_rear_left=as_float(find_value(state, "lSeatVentilateState2")),
        seat_vent_rear_middle=as_float(find_value(state, "mSeatVentilateState2")),
        seat_vent_rear_right=as_float(find_value(state, "rSeatVentilateState2")),
        steering_wheel_heating=flag(find_value(state, "steerWheelHeating")),
        steering_wheel_heat_level=as_float(find_value(state, "steerWheelHeatLevel")),
        windshield_heating=flag(find_value(state, "frontWindshieldHeat")),
        front_defrost=flag(find_value(state, "fWinHeatingState")),
        rear_defrost=flag(find_value(state, "rWinHeatingState")),
        # В Chery IOV боковые зеркала используют ClimateLevelEnum (0–3),
        # несмотря на имя поля sideMirrorHeatSwitch в realtime-ответе.
        side_mirror_heating_level=as_float(
            find_value(state, "sideMirrorHeating", "sideMirrorHeatSwitch")
        ),
        battery_heating_status=as_float(find_value(state, "batteryHeatingSts")),
        battery_preheating_status=as_float(
            find_value(state, "batteryPreheatingStatus")
        ),
        rapid_heating_status=as_float(find_value(state, "rapidHeatSts")),
        rapid_cooling_status=as_float(find_value(state, "rapidColdSts")),
        average_speed_kmh=as_float(find_value(state, "averageSpeed")),
        average_fuel=average_fuel,
        average_fuel_unit=average_fuel_unit,
        average_fuel_l_per_100km=_fuel_l_per_100km(
            average_fuel,
            average_fuel_unit,
            find_value(state, "averageFuelKml"),
        ),
        instant_fuel_consumption=instant_fuel,
        instant_fuel_consumption_unit=instant_fuel_unit,
        instant_fuel_l_per_100km=_fuel_l_per_100km(
            instant_fuel, instant_fuel_unit
        ),
        average_energy_wh_km=_average_energy_wh_km(state),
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
    telemetry.tire_temps_c = {
        "front_left": as_float(find_value(state, "lFrontTyreTemp")),
        "front_right": as_float(find_value(state, "rFrontTyreTemp")),
        "rear_left": as_float(find_value(state, "lRearTyreTemp")),
        "rear_right": as_float(find_value(state, "rRearTyreTemp")),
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
