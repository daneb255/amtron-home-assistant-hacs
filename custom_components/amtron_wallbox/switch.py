"""Switch platform for the Amtron Wallbox integration."""

from __future__ import annotations

from typing import Any

from homeassistant.components.switch import SwitchEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import DOMAIN, PROTOCOL_HCC3
from .coordinator import AmtronModbusCoordinator
from .entity import AmtronEntity


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up Amtron Wallbox switch entities from a config entry."""
    coordinator: AmtronModbusCoordinator = hass.data[DOMAIN][entry.entry_id]

    async_add_entities([AmtronChargingSwitch(coordinator)])


class AmtronChargingSwitch(AmtronEntity, SwitchEntity):
    """Switch to start/stop charging on the Amtron Wallbox."""

    _attr_translation_key = "charging_switch"
    _attr_icon = "mdi:ev-station"

    def __init__(self, coordinator: AmtronModbusCoordinator) -> None:
        """Initialize the switch."""
        super().__init__(coordinator, "charging_switch")

    @property
    def is_on(self) -> bool | None:
        """Return true if charging is active."""
        return (self.coordinator.data or {}).get("cp_status") == 3

    async def async_turn_on(self, **kwargs: Any) -> None:
        """Start charging."""
        if self.coordinator.protocol_variant == PROTOCOL_HCC3:
            reg = self.coordinator.registers.reg_charge_control
            if reg:
                # HCC3: 2 = continue after pause, 4 = start without UID.
                value = 2 if (self.coordinator.data or {}).get("cp_status") == 4 else 4
                success = await self.coordinator.async_write_register(reg, value)
                if success:
                    await self.coordinator.async_request_refresh()
            return

        reg = self.coordinator.registers.reg_cp_availability
        if reg:
            success = await self.coordinator.async_write_register(reg, 1)
            if success:
                await self.coordinator.async_request_refresh()

    async def async_turn_off(self, **kwargs: Any) -> None:
        """Stop charging."""
        if self.coordinator.protocol_variant == PROTOCOL_HCC3:
            reg = self.coordinator.registers.reg_charge_control
            if reg:
                # HCC3: 1 = pause charging.
                success = await self.coordinator.async_write_register(reg, 1)
                if success:
                    await self.coordinator.async_request_refresh()
            return

        reg = self.coordinator.registers.reg_cp_availability
        if reg:
            success = await self.coordinator.async_write_register(reg, 0)
            if success:
                await self.coordinator.async_request_refresh()
