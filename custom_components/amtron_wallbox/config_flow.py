"""Config flow for the Amtron Wallbox integration."""

from __future__ import annotations

import logging
from typing import Any

import voluptuous as vol
from homeassistant import config_entries
from homeassistant.const import CONF_HOST
from homeassistant.core import callback
from homeassistant.data_entry_flow import FlowResult
from homeassistant.helpers.update_coordinator import UpdateFailed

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
    PROTOCOL_VARIANT_LABELS,
    PROTOCOL_VARIANTS,
)
from .coordinator import AmtronModbusCoordinator

_LOGGER = logging.getLogger(__name__)

STEP_USER_SCHEMA = vol.Schema(
    {
        vol.Required(CONF_HOST): str,
        vol.Optional(
            CONF_PROTOCOL_VARIANT, default=DEFAULT_PROTOCOL_VARIANT
        ): vol.In(PROTOCOL_VARIANTS),
        vol.Optional(CONF_MODBUS_PORT, default=DEFAULT_MODBUS_PORT): vol.All(
            vol.Coerce(int), vol.Range(min=1, max=65535)
        ),
        vol.Optional(
            CONF_MODBUS_SLAVE_ID, default=DEFAULT_MODBUS_SLAVE_ID
        ): vol.All(vol.Coerce(int), vol.Range(min=1, max=255)),
        vol.Optional(CONF_SCAN_INTERVAL, default=DEFAULT_SCAN_INTERVAL): vol.All(
            vol.Coerce(int), vol.Range(min=5, max=3600)
        ),
    }
)


class AmtronWallboxConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Handle a config flow for Amtron Wallbox."""

    VERSION = 1

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> FlowResult:
        """Handle the initial step."""
        errors: dict[str, str] = {}

        if user_input is not None:
            host = user_input[CONF_HOST].strip().lower()
            port = user_input[CONF_MODBUS_PORT]
            slave_id = user_input[CONF_MODBUS_SLAVE_ID]
            scan_interval = user_input[CONF_SCAN_INTERVAL]
            protocol_variant = user_input[CONF_PROTOCOL_VARIANT]

            if not host:
                errors[CONF_HOST] = "invalid_host"
            else:
                # Validate connection
                coordinator = AmtronModbusCoordinator(
                    self.hass, host, port, slave_id, scan_interval, protocol_variant
                )
                try:
                    await coordinator._async_update_data()
                except UpdateFailed:
                    errors["base"] = "cannot_connect"
                except Exception:
                    _LOGGER.exception("Unexpected error connecting to wallbox")
                    errors["base"] = "unknown"
                finally:
                    await coordinator.async_close()

            if not errors:
                unique_id = f"{host}:{port}"
                await self.async_set_unique_id(unique_id)
                self._abort_if_unique_id_configured()

                return self.async_create_entry(
                    title=f"Amtron Wallbox ({host})",
                    data={
                        CONF_HOST: host,
                        CONF_MODBUS_PORT: port,
                        CONF_MODBUS_SLAVE_ID: slave_id,
                        CONF_SCAN_INTERVAL: scan_interval,
                        CONF_PROTOCOL_VARIANT: protocol_variant,
                    },
                )

        return self.async_show_form(
            step_id="user",
            data_schema=STEP_USER_SCHEMA,
            errors=errors,
            description_placeholders={
                "protocol_v15": PROTOCOL_VARIANT_LABELS["v1.5"],
                "protocol_bender": PROTOCOL_VARIANT_LABELS["bender_omcci"],
            },
        )

    @staticmethod
    @callback
    def async_get_options_flow(
        config_entry: config_entries.ConfigEntry,
    ) -> AmtronWallboxOptionsFlow:
        """Return the options flow."""
        return AmtronWallboxOptionsFlow(config_entry)


class AmtronWallboxOptionsFlow(config_entries.OptionsFlow):
    """Handle options flow for Amtron Wallbox."""

    def __init__(self, config_entry: config_entries.ConfigEntry) -> None:
        """Initialize options flow."""
        self._entry = config_entry

    async def async_step_init(
        self, user_input: dict[str, Any] | None = None
    ) -> FlowResult:
        """Handle the options step."""
        if user_input is not None:
            return self.async_create_entry(title="", data=user_input)

        schema = vol.Schema(
            {
                vol.Optional(
                    CONF_SCAN_INTERVAL,
                    default=self._entry.options.get(
                        CONF_SCAN_INTERVAL,
                        self._entry.data.get(CONF_SCAN_INTERVAL, DEFAULT_SCAN_INTERVAL),
                    ),
                ): vol.All(vol.Coerce(int), vol.Range(min=5, max=3600)),
                vol.Optional(
                    CONF_PROTOCOL_VARIANT,
                    default=self._entry.options.get(
                        CONF_PROTOCOL_VARIANT,
                        self._entry.data.get(
                            CONF_PROTOCOL_VARIANT, DEFAULT_PROTOCOL_VARIANT
                        ),
                    ),
                ): vol.In(PROTOCOL_VARIANTS),
            }
        )
        return self.async_show_form(step_id="init", data_schema=schema)
