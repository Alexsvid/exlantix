from exlantix.telemetry import extract_state, flag, from_raw


SAMPLE = {
    "vin": "TESTVIN0000000001",
    "nickname": "Мой ET",
    "vehicleModel": "Exlantix ET",
    "onlineStatus": "1",
    "doorLock": "0",  # 0 — закрыт
    "frontLeftDoor": "1",  # 1 — открыта
    "frontRightDoor": "0",
    "backLeftDoor": "0",
    "backRightDoor": "0",
    "frontLeftWindowState": "3",  # 3 — открыто
    "frontRightWindowState": "0",
    "backLeftWindowState": "1",  # 1 — вентиляция
    "backRightWindowState": "0",
    "trunkDoor": "0",
    "hood": "0",
    "chargeState": "1",  # 1 — заряжается
    "chargeGunState": "1",
    "chargingPower": "11.2",
    "remainChargeTime": "95",
    "inCarTemperature": "21.5",
    "vehicleSpeed": "0",
    "odometer": "12345",
    "pureElectricRange": "412",
    "mileageSurplus": "1200",
    "dumpEnergy": "64",
    "lat": "55.7558",
    "lon": "37.6173",
    "lFrontTyre": "2.4",
    "rFrontTyre": "2.5",
    "lRearTyre": "2.6",
    "rRearTyre": "2.7",
    "tirePressureUnit": "bar",
}


def test_flag_semantics() -> None:
    assert flag("1") is True
    assert flag("0") is False
    assert flag(None) is None
    assert flag("unknown") is None


def test_extract_state_from_nested_vehicle() -> None:
    state = extract_state(
        {
            "vin": "VIN",
            "realtime": {"frontLeftDoor": "1", "odometer": "10"},
        }
    )
    assert state["frontLeftDoor"] == "1"
    assert state["vin"] == "VIN"


def test_from_raw_maps_main_fields() -> None:
    telemetry = from_raw(
        "TESTVIN0000000001", SAMPLE, source="bff", capacity_kwh=82
    )
    assert telemetry.vin == "TESTVIN0000000001"
    assert telemetry.source == "bff"
    assert telemetry.name == "Мой ET"
    assert telemetry.model == "Exlantix ET"
    # ``dumpEnergy`` в Chery IOV — это SOC в процентах, а не кВт·ч.
    assert telemetry.battery_percent == 64.0
    assert telemetry.battery_kwh == 52.5  # 64 % от 82 кВт·ч
    assert telemetry.range_km == 412
    assert telemetry.fuel_range_km == 1200
    assert telemetry.total_range_km == 1612  # 412 + 1200
    assert telemetry.odometer_km == 12345
    assert telemetry.charging is True
    assert telemetry.plugged is True
    assert telemetry.charging_power_kw == 11.2
    assert telemetry.charge_remaining_min == 95
    assert telemetry.inside_temp_c == 21.5
    assert telemetry.locked is True
    assert telemetry.trunk_open is False
    assert telemetry.online is True
    assert telemetry.doors["front_left"] is True
    assert telemetry.doors["front_right"] is False
    assert telemetry.windows["front_left"] is True
    assert telemetry.windows["rear_left"] is True
    assert telemetry.tires["front_left"] == 2.4
    assert telemetry.latitude == 55.7558
    assert telemetry.longitude == 37.6173


def test_battery_percent_prefers_soc() -> None:
    telemetry = from_raw("VIN", {"soc": "55", "dumpEnergy": "64"}, capacity_kwh=82)
    assert telemetry.battery_percent == 55


def test_range_fields_follow_tsp_semantics() -> None:
    # Реальный ответ TSP: mileageSurplus — топливо, dynamicCombinedRange — общий.
    state = {
        "dynamicPureElectricRange": "72",
        "mileageSurplus": "621",
        "dynamicCombinedRange": "693",
        "wltcPureElectricRange": "109",
        "wltcMileageSurplus": "941",
        "wltcCombinedRange": "1050",
    }
    telemetry = from_raw("VIN", state)
    assert telemetry.range_km == 72
    assert telemetry.fuel_range_km == 621
    assert telemetry.total_range_km == 693


def test_from_raw_tolerates_missing_fields() -> None:
    telemetry = from_raw("VIN", {"foo": "bar"})
    assert telemetry.battery_percent is None
    assert telemetry.doors["front_left"] is None
    assert telemetry.latitude is None
    assert telemetry.source == "bff"
