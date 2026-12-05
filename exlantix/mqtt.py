"""Публикация телеметрии в MQTT (в том числе с HA discovery)."""

from __future__ import annotations

import json
import logging
from typing import Any

from .config import Settings
from .telemetry import Telemetry

_LOGGER = logging.getLogger(__name__)


def _client_class() -> Any:
    try:
        import paho.mqtt.client as mqtt
    except ImportError as exc:  # pragma: no cover
        raise RuntimeError(
            "Для MQTT установите paho-mqtt: pip install paho-mqtt"
        ) from exc
    # paho-mqtt 2.x требует явную версию callback API
    if hasattr(mqtt, "CallbackAPIVersion"):
        return mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
    return mqtt.Client()


class MqttPublisher:
    """Публикует состояние в ``<base>/<vin>/state``."""

    def __init__(self, settings: Settings) -> None:
        if not settings.mqtt_host:
            raise RuntimeError("Не задан mqtt_host в конфиге")
        self.settings = settings
        self.client = _client_class()
        if settings.mqtt_username:
            self.client.username_pw_set(
                settings.mqtt_username, settings.mqtt_password or None
            )
        self.client.on_connect = self._on_connect
        self.client.on_disconnect = self._on_disconnect
        self._connected = False

    def _on_connect(self, client: Any, userdata: Any, flags: Any, reason: Any, properties: Any = None) -> None:
        self._connected = True
        _LOGGER.info(
            "MQTT подключён: %s:%s", self.settings.mqtt_host, self.settings.mqtt_port
        )

    def _on_disconnect(self, client: Any, userdata: Any, *args: Any) -> None:
        self._connected = False
        _LOGGER.warning("MQTT отключён")

    def connect(self, timeout: float = 10.0) -> None:
        self.client.connect(self.settings.mqtt_host, self.settings.mqtt_port, 60)
        self.client.loop_start()
        deadline = timeout
        while not self._connected and deadline > 0:
            import time

            time.sleep(0.1)
            deadline -= 0.1
        if not self._connected:
            raise RuntimeError("Не удалось подключиться к MQTT")

    def disconnect(self) -> None:
        self.client.loop_stop()
        self.client.disconnect()

    def topic(self, vin: str, suffix: str = "state") -> str:
        return f"{self.settings.mqtt_base_topic.rstrip('/')}/{vin}/{suffix}"

    def publish(self, telemetry: Telemetry) -> None:
        payload = telemetry.to_dict()
        self.client.publish(
            self.topic(telemetry.vin),
            json.dumps(payload, ensure_ascii=False),
            qos=1,
            retain=True,
        )
        if self.settings.mqtt_discovery:
            self.publish_discovery(telemetry)

    def publish_discovery(self, telemetry: Telemetry) -> None:
        vin = telemetry.vin
        device = {
            "identifiers": [f"exlantix_{vin}"],
            "name": telemetry.name or f"EXLANTIX {vin[-6:]}",
            "manufacturer": "EXLANTIX",
            "model": telemetry.model or "EXLANTIX ET",
            "serial_number": vin,
        }
        state_topic = self.topic(vin)
        sensors = [
            ("battery_percent", "Заряд ВВ-батареи", "%", "battery", "measurement"),
            ("battery_kwh", "Остаток энергии", "kWh", "energy_storage", "measurement"),
            ("range_km", "Запас хода (EV)", "km", "distance", "measurement"),
            ("fuel_range_km", "Запас хода на топливе", "km", "distance", "measurement"),
            ("total_range_km", "Общий запас хода", "km", "distance", "measurement"),
            ("odometer_km", "Пробег", "km", "distance", "total_increasing"),
            ("charging_power_kw", "Мощность зарядки", "kW", "power", "measurement"),
            ("inside_temp_c", "Температура в салоне", "°C", "temperature", "measurement"),
            ("outside_temp_c", "Температура за бортом", "°C", "temperature", "measurement"),
            ("speed_kmh", "Скорость", "km/h", "speed", "measurement"),
            ("battery_12v", "Напряжение 12В", "V", "voltage", "measurement"),
        ]
        binary_sensors = [
            ("charging", "Идёт зарядка", "battery_charging"),
            ("plugged", "Кабель подключён", "plug"),
            ("locked", "Центральный замок", "lock"),
            ("trunk_open", "Багажник", "opening"),
            ("online", "На связи", "connectivity"),
        ]
        for key, name, unit, device_class, state_class in sensors:
            config = {
                "name": name,
                "unique_id": f"exlantix_{vin}_{key}",
                "state_topic": state_topic,
                "value_template": f"{{{{ value_json.{key} }}}}",
                "unit_of_measurement": unit,
                "device_class": device_class,
                "state_class": state_class,
                "device": device,
            }
            self._publish_config("sensor", vin, key, config)

        for key, name, device_class in binary_sensors:
            config = {
                "name": name,
                "unique_id": f"exlantix_{vin}_{key}",
                "state_topic": state_topic,
                "value_template": (
                    "{{ 'true' if value_json.%s else "
                    "'false' if value_json.%s is not none else 'unknown' }}"
                    % (key, key)
                ),
                "payload_on": "true",
                "payload_off": "false",
                "device_class": device_class,
                "device": device,
            }
            self._publish_config("binary_sensor", vin, key, config)

        tracker = {
            "name": "Местоположение",
            "unique_id": f"exlantix_{vin}_location",
            "state_topic": state_topic,
            "value_template": "{{ value_json.latitude }},{{ value_json.longitude }}",
            "device": device,
        }
        self._publish_config("device_tracker", vin, "location", tracker)

    def _publish_config(
        self, component: str, vin: str, key: str, config: dict[str, Any]
    ) -> None:
        topic = (
            f"homeassistant/{component}/exlantix_{vin}_{key}/config"
        )
        self.client.publish(
            topic, json.dumps(config, ensure_ascii=False), qos=1, retain=True
        )
