"""Binary sensor platform for the Amtron Wallbox integration."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Callable

from homeassistant.components.binary_sensor import (
    BinarySensorDeviceClass,
    BinarySensorEntity,
    BinarySensorEntityDescription,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import DOMAIN
from .coordinator import AmtronModbusCoordinator
from .entity import AmtronEntity


@dataclass(frozen=True, kw_only=True)
class AmtronBinarySensorDescription(BinarySensorEntityDescription):
    """Describes an Amtron binary sensor entity."""

    value_fn: Callable[[dict[str, Any]], bool | None]


BINARY_SENSORS: tuple[AmtronBinarySensorDescription, ...] = (
    AmtronBinarySensorDescription(
        key="charging_active",
        translation_key="charging_active",
        device_class=BinarySensorDeviceClass.POWER,
        value_fn=lambda d: d.get("cp_status") == 3,
    ),
    AmtronBinarySensorDescription(
        key="vehicle_connected",
        translation_key="vehicle_connected",
        device_class=BinarySensorDeviceClass.CONNECTIVITY,
        value_fn=lambda d: d.get("vehicle_state") in (2, 3, 4),
    ),
    AmtronBinarySensorDescription(
        key="error_active",
        translation_key="error_active",
        device_class=BinarySensorDeviceClass.PROBLEM,
        value_fn=lambda d: d.get("cp_status") == 9,
    ),
    AmtronBinarySensorDescription(
        key="cp_available",
        translation_key="cp_available",
        device_class=BinarySensorDeviceClass.CONNECTIVITY,
        value_fn=lambda d: d.get("cp_availability") == 1,
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up Amtron Wallbox binary sensors from a config entry."""
    coordinator: AmtronModbusCoordinator = hass.data[DOMAIN][entry.entry_id]

    async_add_entities(
        AmtronBinarySensor(coordinator, description)
        for description in BINARY_SENSORS
    )


class AmtronBinarySensor(AmtronEntity, BinarySensorEntity):
    """Representation of an Amtron Wallbox binary sensor."""

    entity_description: AmtronBinarySensorDescription

    def __init__(
        self,
        coordinator: AmtronModbusCoordinator,
        description: AmtronBinarySensorDescription,
    ) -> None:
        """Initialize the binary sensor."""
        super().__init__(coordinator, description.key)
        self.entity_description = description

    @property
    def is_on(self) -> bool | None:
        """Return true if the binary sensor is on."""
        return self.entity_description.value_fn(self.coordinator.data or {})
