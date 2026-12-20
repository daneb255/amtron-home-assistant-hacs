"""Base entity for the Amtron Wallbox integration."""

from __future__ import annotations

from homeassistant.helpers.entity import DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN, MANUFACTURER, MODEL
from .coordinator import AmtronModbusCoordinator


class AmtronEntity(CoordinatorEntity[AmtronModbusCoordinator]):
    """Base class for Amtron Wallbox entities."""

    _attr_has_entity_name = True

    def __init__(
        self,
        coordinator: AmtronModbusCoordinator,
        key: str,
    ) -> None:
        """Initialize the entity."""
        super().__init__(coordinator)
        self._attr_unique_id = f"{coordinator.config_entry.entry_id}_{key}"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, coordinator.config_entry.entry_id)},
            manufacturer=MANUFACTURER,
            model=MODEL,
            name=f"Amtron Wallbox ({coordinator.config_entry.data['host']})",
        )
