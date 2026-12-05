"""Бинарные сенсоры EXLANTIX ET."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass

from homeassistant.components.binary_sensor import (
    BinarySensorDeviceClass,
    BinarySensorEntity,
    BinarySensorEntityDescription,
)
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from . import ExlantixConfigEntry
from .const import DOMAIN
from .coordinator import ExlantixCoordinator
from .entity import ExlantixEntity
from .esteo.telemetry import Telemetry


@dataclass(frozen=True, kw_only=True)
class ExlantixBinarySensorDescription(BinarySensorEntityDescription):
    """Описание бинарного сенсора."""

    value_fn: Callable[[Telemetry], bool | None]
    #: Для device_class=lock: ``on`` должен означать «разблокировано».
    invert: bool = False


def _door(side: str) -> Callable[[Telemetry], bool | None]:
    return lambda telemetry: telemetry.doors.get(side)


def _window(side: str) -> Callable[[Telemetry], bool | None]:
    return lambda telemetry: telemetry.windows.get(side)


BINARY_SENSORS: tuple[ExlantixBinarySensorDescription, ...] = (
    ExlantixBinarySensorDescription(
        key="charging",
        translation_key="charging",
        device_class=BinarySensorDeviceClass.BATTERY_CHARGING,
        value_fn=lambda t: t.charging,
    ),
    ExlantixBinarySensorDescription(
        key="plugged",
        translation_key="plugged",
        device_class=BinarySensorDeviceClass.PLUG,
        value_fn=lambda t: t.plugged,
    ),
    ExlantixBinarySensorDescription(
        key="locked",
        translation_key="locked",
        device_class=BinarySensorDeviceClass.LOCK,
        value_fn=lambda t: t.locked,
        invert=True,
    ),
    ExlantixBinarySensorDescription(
        key="door_fl",
        translation_key="door_fl",
        device_class=BinarySensorDeviceClass.OPENING,
        value_fn=_door("front_left"),
    ),
    ExlantixBinarySensorDescription(
        key="door_fr",
        translation_key="door_fr",
        device_class=BinarySensorDeviceClass.OPENING,
        value_fn=_door("front_right"),
    ),
    ExlantixBinarySensorDescription(
        key="door_rl",
        translation_key="door_rl",
        device_class=BinarySensorDeviceClass.OPENING,
        value_fn=_door("rear_left"),
    ),
    ExlantixBinarySensorDescription(
        key="door_rr",
        translation_key="door_rr",
        device_class=BinarySensorDeviceClass.OPENING,
        value_fn=_door("rear_right"),
    ),
    ExlantixBinarySensorDescription(
        key="window_fl",
        translation_key="window_fl",
        device_class=BinarySensorDeviceClass.OPENING,
        value_fn=_window("front_left"),
    ),
    ExlantixBinarySensorDescription(
        key="window_fr",
        translation_key="window_fr",
        device_class=BinarySensorDeviceClass.OPENING,
        value_fn=_window("front_right"),
    ),
    ExlantixBinarySensorDescription(
        key="window_rl",
        translation_key="window_rl",
        device_class=BinarySensorDeviceClass.OPENING,
        value_fn=_window("rear_left"),
    ),
    ExlantixBinarySensorDescription(
        key="window_rr",
        translation_key="window_rr",
        device_class=BinarySensorDeviceClass.OPENING,
        value_fn=_window("rear_right"),
    ),
    ExlantixBinarySensorDescription(
        key="trunk_open",
        translation_key="trunk_open",
        device_class=BinarySensorDeviceClass.OPENING,
        value_fn=lambda t: t.trunk_open,
    ),
    ExlantixBinarySensorDescription(
        key="hood_open",
        translation_key="hood_open",
        device_class=BinarySensorDeviceClass.OPENING,
        value_fn=lambda t: t.hood_open,
    ),
    ExlantixBinarySensorDescription(
        key="online",
        translation_key="online",
        device_class=BinarySensorDeviceClass.CONNECTIVITY,
        value_fn=lambda t: t.online,
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ExlantixConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    coordinator: ExlantixCoordinator = hass.data[DOMAIN][entry.entry_id].coordinator
    async_add_entities(
        ExlantixBinarySensor(coordinator, description)
        for description in BINARY_SENSORS
    )


class ExlantixBinarySensor(ExlantixEntity, BinarySensorEntity):
    """Бинарный сенсор одного состояния."""

    entity_description: ExlantixBinarySensorDescription

    def __init__(
        self,
        coordinator: ExlantixCoordinator,
        description: ExlantixBinarySensorDescription,
    ) -> None:
        super().__init__(coordinator, description.key)
        self.entity_description = description

    @property
    def is_on(self) -> bool | None:
        value = self.entity_description.value_fn(self.coordinator.data)
        if value is None:
            return None
        return not value if self.entity_description.invert else value
