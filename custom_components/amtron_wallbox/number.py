"""Number platform for the Amtron Wallbox integration."""

from __future__ import annotations

from dataclasses import dataclass

from homeassistant.components.number import (
    NumberDeviceClass,
    NumberEntity,
    NumberEntityDescription,
    NumberMode,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import UnitOfElectricCurrent
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import DOMAIN
from .coordinator import AmtronModbusCoordinator
from .entity import AmtronEntity


@dataclass(frozen=True, kw_only=True)
class AmtronNumberDescription(NumberEntityDescription):
    """Describes an Amtron number entity."""

    # Register attribute name on the ModbusRegisterMap (resolved at runtime)
    register_attr: str
    data_key: str


NUMBERS: tuple[AmtronNumberDescription, ...] = (
    AmtronNumberDescription(
        key="hems_current_limit",
        translation_key="hems_current_limit",
        native_unit_of_measurement=UnitOfElectricCurrent.AMPERE,
        device_class=NumberDeviceClass.CURRENT,
        mode=NumberMode.BOX,
        native_min_value=6.0,
        native_max_value=32.0,
        native_step=1.0,
        register_attr="reg_hems_current_limit",
        data_key="hems_current_limit",
    ),
    AmtronNumberDescription(
        key="safe_current",
        translation_key="safe_current",
        native_unit_of_measurement=UnitOfElectricCurrent.AMPERE,
        device_class=NumberDeviceClass.CURRENT,
        mode=NumberMode.BOX,
        native_min_value=6.0,
        native_max_value=32.0,
        native_step=1.0,
        register_attr="reg_safe_current",
        data_key="safe_current",
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up Amtron Wallbox number entities from a config entry."""
    coordinator: AmtronModbusCoordinator = hass.data[DOMAIN][entry.entry_id]

    entities = []
    for description in NUMBERS:
        register = getattr(coordinator.registers, description.register_attr, None)
        if register:
            entities.append(AmtronNumber(coordinator, description, register))

    async_add_entities(entities)


class AmtronNumber(AmtronEntity, NumberEntity):
    """Representation of an Amtron Wallbox number entity."""

    entity_description: AmtronNumberDescription

    def __init__(
        self,
        coordinator: AmtronModbusCoordinator,
        description: AmtronNumberDescription,
        register: int,
    ) -> None:
        """Initialize the number entity."""
        super().__init__(coordinator, description.key)
        self.entity_description = description
        self._register = register

    @property
    def native_value(self) -> float | None:
        """Return the current value."""
        value = (self.coordinator.data or {}).get(self.entity_description.data_key)
        return float(value) if value is not None else None

    async def async_set_native_value(self, value: float) -> None:
        """Set the value."""
        success = await self.coordinator.async_write_register(
            self._register, int(value)
        )
        if success:
            await self.coordinator.async_request_refresh()
