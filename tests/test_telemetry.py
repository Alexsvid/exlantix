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


def test_from_raw_maps_climate_and_trip_fields() -> None:
    state = {
        "engineState": "1",
        "frontHVACState": "1",
        "frontHvacMode": "2",
        "frontHVACSpeed": "4",
        "frontSetTempLeft": "22.5",
        "frontSetTempRight": "21.0",
        "frontAutoState": "1",
        "backAutoState": "0",
        "ventsMode": "3",
        "hvacDualMode": "1",
        "airQuality": "2",
        "airPurification": "1",
        "dSeatHeatingState": "3",
        "pSeatHeatingState": "1",
        "lSeatHeatingState2": "2",
        "mSeatHeatingState2": "0",
        "rSeatHeatingState2": "1",
        "dSeatVentilateState": "1",
        "pSeatVentilateState": "0",
        "lSeatVentilateState2": "2",
        "mSeatVentilateState2": "0",
        "rSeatVentilateState2": "1",
        "steerWheelHeating": "1",
        "steerWheelHeatLevel": "2",
        "frontWindshieldHeat": "1",
        "fWinHeatingState": "0",
        "rWinHeatingState": "1",
        "sideMirrorHeatSwitch": "2",
        "batteryHeatingSts": "1",
        "batteryPreheatingStatus": "2",
        "rapidHeatSts": "1",
        "rapidColdSts": "0",
        "averageSpeed": "38.5",
        "averageFuel": "7.4",
        "averageFuelUnit": "L/100km",
        "averageFuelKml": "13.5",
        "insFuelConsum": "5.2",
        "insFuelConsumUnit": "L/100km",
        "avgHkPowerWhkm": "165.5",
        "lFrontTyreTemp": "24",
        "rFrontTyreTemp": "25",
        "lRearTyreTemp": "26",
        "rRearTyreTemp": "27",
    }
    telemetry = from_raw("VIN", state)

    assert telemetry.engine_on is True
    assert telemetry.climate_on is True
    assert telemetry.climate_mode == 2
    assert telemetry.climate_fan_speed == 4
    assert telemetry.climate_set_temp_left_c == 22.5
    assert telemetry.climate_set_temp_right_c == 21.0
    assert telemetry.climate_auto is True
    assert telemetry.rear_climate_auto is False
    assert telemetry.climate_airflow_mode == 3
    assert telemetry.climate_dual_zone is True
    assert telemetry.air_quality == 2
    assert telemetry.air_purification is True
    assert telemetry.seat_heat_driver == 3
    assert telemetry.seat_heat_passenger == 1
    assert telemetry.seat_heat_rear_left == 2
    assert telemetry.seat_heat_rear_middle == 0
    assert telemetry.seat_heat_rear_right == 1
    assert telemetry.seat_vent_driver == 1
    assert telemetry.seat_vent_passenger == 0
    assert telemetry.seat_vent_rear_left == 2
    assert telemetry.seat_vent_rear_middle == 0
    assert telemetry.seat_vent_rear_right == 1
    assert telemetry.steering_wheel_heating is True
    assert telemetry.steering_wheel_heat_level == 2
    assert telemetry.windshield_heating is True
    assert telemetry.front_defrost is False
    assert telemetry.rear_defrost is True
    assert telemetry.side_mirror_heating_level == 2
    assert telemetry.battery_heating_status == 1
    assert telemetry.battery_preheating_status == 2
    assert telemetry.rapid_heating_status == 1
    assert telemetry.rapid_cooling_status == 0
    assert telemetry.average_speed_kmh == 38.5
    assert telemetry.average_fuel == 7.4
    assert telemetry.average_fuel_unit == "L/100km"
    assert telemetry.average_fuel_l_per_100km == 7.4
    assert telemetry.instant_fuel_consumption == 5.2
    assert telemetry.instant_fuel_consumption_unit == "L/100km"
    assert telemetry.instant_fuel_l_per_100km == 5.2
    assert telemetry.average_energy_wh_km == 165.5
    assert telemetry.tire_temps_c == {
        "front_left": 24.0,
        "front_right": 25.0,
        "rear_left": 26.0,
        "rear_right": 27.0,
    }


def test_fuel_consumption_converts_units() -> None:
    km_per_l = from_raw(
        "VIN", {"averageFuel": "14", "averageFuelUnit": "km/l"}
    )
    assert km_per_l.average_fuel_l_per_100km == 7.1

    mpg = from_raw("VIN", {"averageFuel": "30", "averageFuelUnit": "mpg"})
    assert mpg.average_fuel_l_per_100km == 7.8

    fallback_kml = from_raw(
        "VIN",
        {"averageFuel": "999", "averageFuelUnit": "unknown", "averageFuelKml": "12.5"},
    )
    assert fallback_kml.average_fuel_l_per_100km == 8.0


def test_average_energy_fallbacks() -> None:
    wh_50km = from_raw("VIN", {"avgHkPowerWh50km": "8500"})
    assert wh_50km.average_energy_wh_km == 170.0

    kwh_50km = from_raw("VIN", {"avgHkPowerKwh50km": "8.5"})
    assert kwh_50km.average_energy_wh_km == 170.0
