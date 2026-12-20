"""Select platform for the Amtron Wallbox integration."""

from __future__ import annotations

from dataclasses import dataclass

from homeassistant.components.select import SelectEntity, SelectEntityDescription
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import DOMAIN
from .coordinator import AmtronModbusCoordinator
from .entity import AmtronEntity


@dataclass(frozen=True, kw_only=True)
class AmtronSelectDescription(SelectEntityDescription):
    """Describes an Amtron select entity."""

    register_attr: str
    data_key: str
    options_map_attr: str


SELECTS: tuple[AmtronSelectDescription, ...] = (
    AmtronSelectDescription(
        key="phase_switch_mode",
        translation_key="phase_switch_mode",
        register_attr="reg_phase_switch_mode",
        data_key="phase_switch_mode",
        options_map_attr="phase_switch_mode_map",
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up Amtron Wallbox select entities from a config entry."""
    coordinator: AmtronModbusCoordinator = hass.data[DOMAIN][entry.entry_id]

    entities = []
    for description in SELECTS:
        register = getattr(coordinator.registers, description.register_attr, None)
        options_map = getattr(coordinator.registers, description.options_map_attr, None)
        if register and options_map:
            entities.append(
                AmtronSelect(coordinator, description, register, options_map)
            )

    async_add_entities(entities)


class AmtronSelect(AmtronEntity, SelectEntity):
    """Representation of an Amtron Wallbox select entity."""

    entity_description: AmtronSelectDescription

    def __init__(
        self,
        coordinator: AmtronModbusCoordinator,
        description: AmtronSelectDescription,
        register: int,
        options_map: dict[int, str],
    ) -> None:
        """Initialize the select entity."""
        super().__init__(coordinator, description.key)
        self.entity_description = description
        self._register = register
        self._options_map = options_map
        self._attr_options = list(options_map.values())

    @property
    def current_option(self) -> str | None:
        """Return the current selected option."""
        value = (self.coordinator.data or {}).get(self.entity_description.data_key)
        if value is None:
            return None
        return self._options_map.get(value)

    async def async_select_option(self, option: str) -> None:
        """Select an option."""
        for reg_value, opt in self._options_map.items():
            if opt == option:
                success = await self.coordinator.async_write_register(
                    self._register, reg_value
                )
                if success:
                    await self.coordinator.async_request_refresh()
                return
