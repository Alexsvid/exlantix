"""GPS-положение автомобиля."""

from __future__ import annotations

from typing import Any

from homeassistant.components.device_tracker import SourceType, TrackerEntity
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from . import ExlantixConfigEntry
from .const import DOMAIN
from .coordinator import ExlantixCoordinator
from .entity import ExlantixEntity


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ExlantixConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Добавить трекер с координатами из TSP."""
    coordinator: ExlantixCoordinator = hass.data[DOMAIN][entry.entry_id].coordinator
    async_add_entities([ExlantixTracker(coordinator)])


class ExlantixTracker(ExlantixEntity, TrackerEntity):
    """Координаты автомобиля (``lat``/``lon`` из Chery TSP)."""

    _attr_translation_key = "location"
    _attr_entity_category = None
    _attr_source_type = SourceType.GPS

    def __init__(self, coordinator: ExlantixCoordinator) -> None:
        super().__init__(coordinator, "location")

    @property
    def latitude(self) -> float | None:
        return self.coordinator.data.latitude

    @property
    def longitude(self) -> float | None:
        return self.coordinator.data.longitude

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        address = self.coordinator.data.address
        return {"address": address} if address else {}
