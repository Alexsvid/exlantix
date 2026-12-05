"""Базовые сущности EXLANTIX ET."""

from __future__ import annotations

from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN
from .coordinator import ExlantixCoordinator


class ExlantixEntity(CoordinatorEntity[ExlantixCoordinator]):
    """Общая база: привязка к устройству и уникальный id."""

    _attr_has_entity_name = True

    def __init__(self, coordinator: ExlantixCoordinator, key: str) -> None:
        super().__init__(coordinator)
        self._attr_unique_id = f"{coordinator.vin}_{key}"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, coordinator.vin)},
            manufacturer="EXLANTIX",
            model=coordinator.vehicle_model or "Exlantix ET",
            name=coordinator.vehicle_name or f"EXLANTIX {coordinator.vin[-6:]}",
            serial_number=coordinator.vin,
        )
