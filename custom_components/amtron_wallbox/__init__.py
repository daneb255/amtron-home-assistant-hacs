"""The Amtron Wallbox integration."""

from __future__ import annotations

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_HOST, Platform
from homeassistant.core import HomeAssistant

from .const import (
    CONF_MODBUS_PORT,
    CONF_MODBUS_SLAVE_ID,
    CONF_PROTOCOL_VARIANT,
    CONF_SCAN_INTERVAL,
    DEFAULT_MODBUS_PORT,
    DEFAULT_MODBUS_SLAVE_ID,
    DEFAULT_PROTOCOL_VARIANT,
    DEFAULT_SCAN_INTERVAL,
    DOMAIN,
)
from .coordinator import AmtronModbusCoordinator

PLATFORMS: list[Platform] = [
    Platform.SENSOR,
    Platform.NUMBER,
    Platform.SWITCH,
    Platform.SELECT,
    Platform.BINARY_SENSOR,
]


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Set up Amtron Wallbox from a config entry."""
    host: str = entry.data[CONF_HOST]
    port: int = entry.data.get(CONF_MODBUS_PORT, DEFAULT_MODBUS_PORT)
    slave_id: int = entry.data.get(CONF_MODBUS_SLAVE_ID, DEFAULT_MODBUS_SLAVE_ID)
    scan_interval: int = entry.options.get(
        CONF_SCAN_INTERVAL,
        entry.data.get(CONF_SCAN_INTERVAL, DEFAULT_SCAN_INTERVAL),
    )
    protocol_variant: str = entry.options.get(
        CONF_PROTOCOL_VARIANT,
        entry.data.get(CONF_PROTOCOL_VARIANT, DEFAULT_PROTOCOL_VARIANT),
    )

    coordinator = AmtronModbusCoordinator(
        hass, host, port, slave_id, scan_interval, protocol_variant
    )
    await coordinator.async_config_entry_first_refresh()

    hass.data.setdefault(DOMAIN, {})[entry.entry_id] = coordinator

    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)

    entry.async_on_unload(entry.add_update_listener(_async_update_listener))
    return True


async def _async_update_listener(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Handle options update."""
    await hass.config_entries.async_reload(entry.entry_id)


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Unload a config entry."""
    if unload_ok := await hass.config_entries.async_unload_platforms(entry, PLATFORMS):
        coordinator: AmtronModbusCoordinator = hass.data[DOMAIN].pop(entry.entry_id)
        await coordinator.async_close()
    return unload_ok
