"""Data update coordinator for the Amtron Wallbox integration."""

from __future__ import annotations

import logging
from datetime import timedelta
from typing import Any

from homeassistant.core import HomeAssistant
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .const import (
    DOMAIN,
    METER_BLOCK_COUNT,
    MODBUS_CONNECT_TIMEOUT,
    REG_CP_STATUS,
    REG_ENERGY_L1,
    REG_HEMS_CURRENT_LIMIT,
    REG_MAX_CURRENT_EV,
    REG_PHASE_SWITCH_MODE,
    REG_SAFE_CURRENT,
    REG_SESSION_ENERGY,
    REG_SIGNALED_CURRENT,
    REG_VEHICLE_STATE,
)

_LOGGER = logging.getLogger(__name__)


def _to_uint32(high: int, low: int) -> int:
    """Combine two registers into an unsigned 32-bit value, high word first."""
    return (high << 16) | low


def _to_int32(high: int, low: int) -> int:
    """Combine two registers into a signed 32-bit value, high word first."""
    val = (high << 16) | low
    return val - 4294967296 if val > 2147483647 else val


class AmtronModbusCoordinator(DataUpdateCoordinator[dict[str, Any]]):
    """Coordinator for Modbus TCP communication with the Amtron wallbox."""

    def __init__(
        self,
        hass: HomeAssistant,
        host: str,
        port: int,
        slave_id: int,
        scan_interval: int,
    ) -> None:
        """Initialize the coordinator."""
        super().__init__(
            hass,
            _LOGGER,
            name=f"{DOMAIN}_modbus",
            update_interval=timedelta(seconds=scan_interval),
        )
        self._host = host
        self._port = port
        self._slave_id = slave_id
        self._client = None

    def _discard_client(self) -> None:
        """Close the current client, if any."""
        if self._client is not None:
            self._client.close()
            self._client = None

    async def _get_client(self):
        """Get or create a connected Modbus TCP client."""
        from pymodbus.client import AsyncModbusTcpClient

        if self._client is not None and self._client.connected:
            return self._client

        self._discard_client()

        self._client = AsyncModbusTcpClient(
            self._host,
            port=self._port,
            timeout=MODBUS_CONNECT_TIMEOUT,
            reconnect_delay=0,
        )
        await self._client.connect()

        if not self._client.connected:
            self._discard_client()
            raise UpdateFailed(
                f"No Modbus TCP connection to {self._host}:{self._port} — "
                "the wallbox serves a single Modbus client at a time. "
                "Check for other HA instances or energy managers holding the connection."
            )

        return self._client

    async def _async_update_data(self) -> dict[str, Any]:
        """Fetch data from the wallbox via Modbus TCP."""
        try:
            client = await self._get_client()
            data: dict[str, Any] = {}

            # CP status (104) + error codes (105-112)
            r = await client.read_holding_registers(
                REG_CP_STATUS, count=9, device_id=self._slave_id
            )
            if not r.isError() and len(r.registers) >= 9:
                regs = r.registers
                data["cp_status"] = regs[0]
                data["error_codes"] = [
                    _to_uint32(regs[i], regs[i + 1]) for i in range(1, 9, 2)
                ]

            # Vehicle state (122) - read separately, register 123 is not readable
            r = await client.read_holding_registers(
                REG_VEHICLE_STATE, count=1, device_id=self._slave_id
            )
            if not r.isError():
                data["vehicle_state"] = r.registers[0]

            # CP availability (124)
            r = await client.read_holding_registers(
                REG_VEHICLE_STATE + 2, count=1, device_id=self._slave_id
            )
            if not r.isError():
                data["cp_availability"] = r.registers[0]

            # Safe current + comm timeout: 131-132
            r = await client.read_holding_registers(
                REG_SAFE_CURRENT, count=2, device_id=self._slave_id
            )
            if not r.isError():
                data["safe_current"] = r.registers[0]
                data["comm_timeout"] = r.registers[1]

            # Meter block 200-227 (int32 values, high word first)
            r = await client.read_holding_registers(
                REG_ENERGY_L1, count=METER_BLOCK_COUNT, device_id=self._slave_id
            )
            if not r.isError() and len(r.registers) >= METER_BLOCK_COUNT:
                regs = r.registers
                # Energy 200-205 [Wh] -> kWh
                data["energy_l1"] = round(_to_int32(regs[0], regs[1]) / 1000.0, 3)
                data["energy_l2"] = round(_to_int32(regs[2], regs[3]) / 1000.0, 3)
                data["energy_l3"] = round(_to_int32(regs[4], regs[5]) / 1000.0, 3)
                # Power 206-211 [W]
                data["power_l1"] = _to_int32(regs[6], regs[7])
                data["power_l2"] = _to_int32(regs[8], regs[9])
                data["power_l3"] = _to_int32(regs[10], regs[11])
                # Current 212-217 [mA] -> A
                data["current_l1"] = round(_to_int32(regs[12], regs[13]) / 1000.0, 3)
                data["current_l2"] = round(_to_int32(regs[14], regs[15]) / 1000.0, 3)
                data["current_l3"] = round(_to_int32(regs[16], regs[17]) / 1000.0, 3)
                # Total energy 218-219 [Wh] -> kWh
                data["total_energy"] = round(_to_int32(regs[18], regs[19]) / 1000.0, 3)
                # Total power 220-221 [W]
                data["total_power"] = _to_int32(regs[20], regs[21])
                # Voltage 222-227 [V]
                data["voltage_l1"] = _to_int32(regs[22], regs[23])
                data["voltage_l2"] = _to_int32(regs[24], regs[25])
                data["voltage_l3"] = _to_int32(regs[26], regs[27])

            # Signaled current: 706
            r = await client.read_holding_registers(
                REG_SIGNALED_CURRENT, count=1, device_id=self._slave_id
            )
            if not r.isError():
                data["signaled_current"] = r.registers[0]

            # Max current EV: 715
            r = await client.read_holding_registers(
                REG_MAX_CURRENT_EV, count=1, device_id=self._slave_id
            )
            if not r.isError():
                data["max_current_ev"] = r.registers[0]

            # Session data: 716-719 (2 x uint32)
            r = await client.read_holding_registers(
                REG_SESSION_ENERGY, count=4, device_id=self._slave_id
            )
            if not r.isError() and len(r.registers) >= 4:
                regs = r.registers
                data["session_energy"] = round(
                    _to_uint32(regs[0], regs[1]) / 1000.0, 3
                )
                data["session_duration"] = _to_uint32(regs[2], regs[3])

            # HEMS current limit: 2000
            r = await client.read_holding_registers(
                REG_HEMS_CURRENT_LIMIT, count=1, device_id=self._slave_id
            )
            if not r.isError():
                data["hems_current_limit"] = r.registers[0]

            # Phase switch mode: 2020
            r = await client.read_holding_registers(
                REG_PHASE_SWITCH_MODE, count=1, device_id=self._slave_id
            )
            if not r.isError():
                data["phase_switch_mode"] = r.registers[0]

            return data

        except UpdateFailed:
            raise
        except Exception as err:
            self._discard_client()
            raise UpdateFailed(f"Modbus communication error: {err}") from err

    async def async_write_register(self, address: int, value: int) -> bool:
        """Write a single register to the wallbox."""
        try:
            client = await self._get_client()
            result = await client.write_register(
                address, value, device_id=self._slave_id
            )
            return not result.isError()
        except Exception as err:
            _LOGGER.error("Failed to write register %s = %s: %s", address, value, err)
            self._discard_client()
            return False

    async def async_close(self) -> None:
        """Close the Modbus connection."""
        self._discard_client()
