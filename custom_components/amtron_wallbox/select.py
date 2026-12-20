"""Select platform for the Amtron Wallbox integration."""

from __future__ import annotations

from dataclasses import dataclass

from homeassistant.components.select import SelectEntity, SelectEntityDescription
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import DOMAIN, PHASE_SWITCH_MODE_MAP, REG_PHASE_SWITCH_MODE
from .coordinator import AmtronModbusCoordinator
from .entity import AmtronEntity


@dataclass(frozen=True, kw_only=True)
class AmtronSelectDescription(SelectEntityDescription):
    """Describes an Amtron select entity."""

    register: int
    data_key: str
    options_map: dict[int, str]


SELECTS: tuple[AmtronSelectDescription, ...] = (
    AmtronSelectDescription(
        key="phase_switch_mode",
        translation_key="phase_switch_mode",
        options=list(PHASE_SWITCH_MODE_MAP.values()),
        register=REG_PHASE_SWITCH_MODE,
        data_key="phase_switch_mode",
        options_map=PHASE_SWITCH_MODE_MAP,
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up Amtron Wallbox select entities from a config entry."""
    coordinator: AmtronModbusCoordinator = hass.data[DOMAIN][entry.entry_id]

    async_add_entities(
        AmtronSelect(coordinator, description) for description in SELECTS
    )


class AmtronSelect(AmtronEntity, SelectEntity):
    """Representation of an Amtron Wallbox select entity."""

    entity_description: AmtronSelectDescription

    def __init__(
        self,
        coordinator: AmtronModbusCoordinator,
        description: AmtronSelectDescription,
    ) -> None:
        """Initialize the select entity."""
        super().__init__(coordinator, description.key)
        self.entity_description = description

    @property
    def current_option(self) -> str | None:
        """Return the current selected option."""
        value = (self.coordinator.data or {}).get(self.entity_description.data_key)
        if value is None:
            return None
        return self.entity_description.options_map.get(value)

    async def async_select_option(self, option: str) -> None:
        """Select an option."""
        # Reverse lookup: find the register value for the selected option
        for reg_value, opt in self.entity_description.options_map.items():
            if opt == option:
                success = await self.coordinator.async_write_register(
                    self.entity_description.register, reg_value
                )
                if success:
                    await self.coordinator.async_request_refresh()
                return
