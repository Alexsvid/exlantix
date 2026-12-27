"""Накопительная статистика пробега, топлива и энергии.

Chery TSP отдаёт только мгновенные значения (одометр, SOC, уровень
топлива), поэтому расход приходится считать по приростам между опросами.
:class:`ConsumptionTracker` хранит накопительные счётчики и последние
значения, чтобы их можно было сохранить в HA Store и восстановить после
перезапуска.

Модуль намеренно не зависит от Home Assistant: его использует
вендоренная копия в HA-компоненте, а CLI может применять для своих
расчётов.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from typing import Any

from .telemetry import Telemetry

#: Минимальный пробег, после которого расход имеет смысл показывать.
MIN_DISTANCE_FOR_CONSUMPTION_KM = 10.0

#: Точность накопительных счётчиков. Без округления сложение float даёт
#: «хвосты» вроде 43.599999999999994, которые затем попадают в utility_meter
#: и статистику HA.
DISTANCE_PRECISION = 2
COUNTER_PRECISION = 3

STORE_VERSION = 1


def _number(value: Any) -> float | None:
    """Привести значение к float, отбросив bool и мусор."""
    if value is None or isinstance(value, bool):
        return None
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def _percent(value: Any) -> float | None:
    number = _number(value)
    if number is None or not 0.0 <= number <= 100.0:
        return None
    return number


def _odometer(value: Any) -> float | None:
    number = _number(value)
    if number is None or number < 0.0:
        return None
    return number


@dataclass
class ConsumptionTracker:
    """Накопительные счётчики и последние опорные значения.

    Первый опрос только запоминает одометр/SOC/уровень топлива. Дальше:

    * пробег — сумма положительных приростов одометра;
    * топливо — падения уровня топлива, пересчитанные в литры;
    * энергия — падения SOC, пересчитанные в кВт·ч;
    * заряд — рост SOC во время зарядки, пересчитанный в кВт·ч.

    Учитываются только изменения на отрезках, где вырос одометр, кроме
    зарядки: так стоянка с климатом и шум датчиков не попадают в расход
    на 100 км.
    """

    battery_capacity_kwh: float = 0.0
    fuel_tank_capacity_l: float = 0.0

    distance_km: float = 0.0
    fuel_used_l: float = 0.0
    energy_used_kwh: float = 0.0
    energy_charged_kwh: float = 0.0

    last_odometer_km: float | None = None
    last_battery_percent: float | None = None
    last_fuel_percent: float | None = None

    def update(self, telemetry: Telemetry) -> bool:
        """Учесть новый снимок телеметрии.

        Возвращает ``True``, если изменились счётчики или опорные значения
        и состояние нужно сохранить.
        """
        changed = False
        distance_delta = 0.0

        odometer = _odometer(telemetry.odometer_km)
        if odometer is not None:
            if self.last_odometer_km is None:
                self.last_odometer_km = odometer
                changed = True
            elif odometer >= self.last_odometer_km:
                delta = odometer - self.last_odometer_km
                if delta > 0.0:
                    self.distance_km = round(self.distance_km + delta, DISTANCE_PRECISION)
                    distance_delta = delta
                    changed = True
                if self.last_odometer_km != odometer:
                    self.last_odometer_km = odometer
                    changed = True
            # Отрицательная дельта — почти всегда сбой TSP (0 или устаревшее
            # значение), а не замена приборной панели. Если принять такое
            # значение за новую точку отсчёта, после возврата к реальному
            # одометру тот же пробег посчитается второй раз. Поэтому откат
            # игнорируем и ждём, пока одометр снова превысит last_odometer_km.

        fuel_percent = _percent(telemetry.fuel_percent)
        if fuel_percent is not None:
            if (
                self.last_fuel_percent is not None
                and self.fuel_tank_capacity_l > 0.0
                and distance_delta > 0.0
            ):
                consumed = (
                    (self.last_fuel_percent - fuel_percent) * self.fuel_tank_capacity_l / 100.0
                )
                if consumed > 0.0:
                    self.fuel_used_l = round(self.fuel_used_l + consumed, COUNTER_PRECISION)
                    changed = True
            if self.last_fuel_percent != fuel_percent:
                self.last_fuel_percent = fuel_percent
                changed = True

        battery_percent = _percent(telemetry.battery_percent)
        if battery_percent is not None:
            if self.last_battery_percent is not None and self.battery_capacity_kwh > 0.0:
                difference = self.last_battery_percent - battery_percent
                if difference > 0.0 and distance_delta > 0.0:
                    self.energy_used_kwh = round(
                        self.energy_used_kwh
                        + difference * self.battery_capacity_kwh / 100.0,
                        COUNTER_PRECISION,
                    )
                    changed = True
                elif difference < 0.0 and (telemetry.charging or telemetry.plugged):
                    self.energy_charged_kwh = round(
                        self.energy_charged_kwh
                        - difference * self.battery_capacity_kwh / 100.0,
                        COUNTER_PRECISION,
                    )
                    changed = True
            if self.last_battery_percent != battery_percent:
                self.last_battery_percent = battery_percent
                changed = True

        return changed

    @property
    def fuel_volume_l(self) -> float | None:
        """Текущий объём топлива в баке, если известен объём бака."""
        if self.fuel_tank_capacity_l <= 0.0 or self.last_fuel_percent is None:
            return None
        return round(self.last_fuel_percent * self.fuel_tank_capacity_l / 100.0, 1)

    @property
    def fuel_l_per_100km(self) -> float | None:
        """Средний расход топлива на 100 км с момента первого опроса."""
        if self.fuel_tank_capacity_l <= 0.0 or self.distance_km < MIN_DISTANCE_FOR_CONSUMPTION_KM:
            return None
        return round(self.fuel_used_l / self.distance_km * 100.0, 1)

    @property
    def energy_kwh_per_100km(self) -> float | None:
        """Средний расход электроэнергии на 100 км."""
        if self.battery_capacity_kwh <= 0.0 or self.distance_km < MIN_DISTANCE_FOR_CONSUMPTION_KM:
            return None
        return round(self.energy_used_kwh / self.distance_km * 100.0, 1)

    def to_dict(self) -> dict[str, Any]:
        """Сериализовать состояние для HA Store."""
        return {
            "version": STORE_VERSION,
            "distance_km": self.distance_km,
            "fuel_used_l": self.fuel_used_l,
            "energy_used_kwh": self.energy_used_kwh,
            "energy_charged_kwh": self.energy_charged_kwh,
            "last_odometer_km": self.last_odometer_km,
            "last_battery_percent": self.last_battery_percent,
            "last_fuel_percent": self.last_fuel_percent,
        }

    def restore(self, data: Mapping[str, Any] | None) -> None:
        """Восстановить счётчики из HA Store.

        Ёмкости батареи и бака не восстанавливаются: они берутся из
        текущих настроек записи.
        """
        if not isinstance(data, Mapping):
            return
        version = _number(data.get("version"))
        if version is not None and version > STORE_VERSION:
            return

        for name, precision in (
            ("distance_km", DISTANCE_PRECISION),
            ("fuel_used_l", COUNTER_PRECISION),
            ("energy_used_kwh", COUNTER_PRECISION),
            ("energy_charged_kwh", COUNTER_PRECISION),
        ):
            value = _number(data.get(name))
            if value is not None and value >= 0.0:
                setattr(self, name, round(value, precision))

        odometer = _odometer(data.get("last_odometer_km"))
        if odometer is not None:
            self.last_odometer_km = odometer
        # Суммарный пробег с момента первого опроса не может превышать
        # показание одометра. Превышение означает, что старая версия учла
        # откат одометра как замену панели и посчитала один пробег дважды.
        if (
            self.last_odometer_km is not None
            and self.last_odometer_km > 0.0
            and self.distance_km > self.last_odometer_km
        ):
            self.distance_km = round(self.last_odometer_km, DISTANCE_PRECISION)

        battery_percent = _percent(data.get("last_battery_percent"))
        if battery_percent is not None:
            self.last_battery_percent = battery_percent

        fuel_percent = _percent(data.get("last_fuel_percent"))
        if fuel_percent is not None:
            self.last_fuel_percent = fuel_percent
