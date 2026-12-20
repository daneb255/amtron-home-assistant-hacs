"""Data update coordinator for the Amtron Wallbox integration."""

from __future__ import annotations

import logging
from datetime import timedelta
from typing import Any

from homeassistant.core import HomeAssistant
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .const import (
    DEFAULT_PROTOCOL_VARIANT,
    DOMAIN,
    MODBUS_CONNECT_TIMEOUT,
    PROTOCOL_HCC3,
    ModbusRegisterMap,
    get_register_map,
)

_LOGGER = logging.getLogger(__name__)


def _to_uint32(high: int, low: int) -> int:
    """Combine two registers into an unsigned 32-bit value, high word first."""
    return (high << 16) | low


def _to_uint32_le(low: int, high: int) -> int:
    """Combine two registers into an unsigned 32-bit value, low word first (HCC3)."""
    return (high << 16) | low


def _to_int32(high: int, low: int) -> int:
    """Combine two registers into a signed 32-bit value, high word first."""
    val = (high << 16) | low
    return val - 4294967296 if val > 2147483647 else val


def _registers_to_ascii(registers: list[int]) -> str:
    """Convert Modbus registers to ASCII string (2 chars per register, high byte first)."""
    raw = bytearray()
    for reg in registers:
        raw.append((reg >> 8) & 0xFF)
        raw.append(reg & 0xFF)
    return raw.split(b"\x00", maxsplit=1)[0].decode("ascii", errors="ignore").strip()


class AmtronModbusCoordinator(DataUpdateCoordinator[dict[str, Any]]):
    """Coordinator for Modbus TCP communication with the Amtron wallbox."""

    def __init__(
        self,
        hass: HomeAssistant,
        host: str,
        port: int,
        slave_id: int,
        scan_interval: int,
        protocol_variant: str = DEFAULT_PROTOCOL_VARIANT,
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
        self._protocol_variant = protocol_variant
        self._registers: ModbusRegisterMap = get_register_map(protocol_variant)
        self._client = None

    @property
    def registers(self) -> ModbusRegisterMap:
        """Return the register map for the configured protocol variant."""
        return self._registers

    @property
    def protocol_variant(self) -> str:
        """Return the configured protocol variant."""
        return self._protocol_variant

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
            reg = self._registers
            data: dict[str, Any] = {}

            if self._protocol_variant == PROTOCOL_HCC3:
                return await self._async_update_hcc3(client)

            # --- Protocol detection (Bender OMCCI variant only) ---
            if reg.reg_protocol_version:
                r = await client.read_holding_registers(
                    reg.reg_protocol_version, count=2, device_id=self._slave_id
                )
                if not r.isError() and len(r.registers) >= 2:
                    data["protocol_version"] = _registers_to_ascii(r.registers)

            if reg.reg_charge_point_model:
                r = await client.read_holding_registers(
                    reg.reg_charge_point_model, count=10, device_id=self._slave_id
                )
                if not r.isError() and len(r.registers) >= 10:
                    data["charge_point_model"] = _registers_to_ascii(r.registers)

            if reg.reg_device_id:
                r = await client.read_holding_registers(
                    reg.reg_device_id, count=1, device_id=self._slave_id
                )
                if not r.isError():
                    data["device_id"] = _registers_to_ascii(r.registers)

            # --- CP status + error codes ---
            r = await client.read_holding_registers(
                reg.reg_cp_status, count=9, device_id=self._slave_id
            )
            if not r.isError() and len(r.registers) >= 9:
                regs = r.registers
                data["cp_status"] = regs[0]
                data["error_codes"] = [
                    _to_uint32(regs[i], regs[i + 1]) for i in range(1, 9, 2)
                ]

            # --- Vehicle state ---
            r = await client.read_holding_registers(
                reg.reg_vehicle_state, count=1, device_id=self._slave_id
            )
            if not r.isError():
                data["vehicle_state"] = r.registers[0]

            # --- CP availability ---
            if reg.reg_cp_availability:
                r = await client.read_holding_registers(
                    reg.reg_cp_availability, count=1, device_id=self._slave_id
                )
                if not r.isError():
                    data["cp_availability"] = r.registers[0]

            # --- Relay state (Bender OMCCI) ---
            if reg.reg_relay_state:
                r = await client.read_holding_registers(
                    reg.reg_relay_state, count=1, device_id=self._slave_id
                )
                if not r.isError():
                    data["relay_state"] = r.registers[0]

            # --- Safe current + comm timeout ---
            if reg.reg_safe_current:
                r = await client.read_holding_registers(
                    reg.reg_safe_current, count=2, device_id=self._slave_id
                )
                if not r.isError():
                    data["safe_current"] = r.registers[0]
                    data["comm_timeout"] = r.registers[1]

            # --- Meter block (200-227) ---
            r = await client.read_holding_registers(
                reg.reg_meter_block_start,
                count=reg.meter_block_count,
                device_id=self._slave_id,
            )
            if not r.isError() and len(r.registers) >= reg.meter_block_count:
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

            # --- Signaled current ---
            if reg.reg_signaled_current:
                r = await client.read_holding_registers(
                    reg.reg_signaled_current, count=1, device_id=self._slave_id
                )
                if not r.isError():
                    data["signaled_current"] = r.registers[0]

            # --- Max current EV ---
            if reg.reg_max_current_ev:
                r = await client.read_holding_registers(
                    reg.reg_max_current_ev, count=1, device_id=self._slave_id
                )
                if not r.isError():
                    data["max_current_ev"] = r.registers[0]

            # --- Session data ---
            if reg.reg_session_energy:
                r = await client.read_holding_registers(
                    reg.reg_session_energy, count=4, device_id=self._slave_id
                )
                if not r.isError() and len(r.registers) >= 4:
                    regs = r.registers
                    data["session_energy"] = round(
                        _to_uint32(regs[0], regs[1]) / 1000.0, 3
                    )
                    data["session_duration"] = _to_uint32(regs[2], regs[3])

            # --- HEMS current limit ---
            if reg.reg_hems_current_limit:
                r = await client.read_holding_registers(
                    reg.reg_hems_current_limit, count=1, device_id=self._slave_id
                )
                if not r.isError():
                    data["hems_current_limit"] = r.registers[0]

            # --- Phase switch mode ---
            if reg.reg_phase_switch_mode:
                r = await client.read_holding_registers(
                    reg.reg_phase_switch_mode, count=1, device_id=self._slave_id
                )
                if not r.isError():
                    data["phase_switch_mode"] = r.registers[0]

            # --- Assigned phases (Bender OMCCI) ---
            if reg.reg_assigned_phases:
                r = await client.read_holding_registers(
                    reg.reg_assigned_phases, count=1, device_id=self._slave_id
                )
                if not r.isError():
                    data["assigned_phases"] = r.registers[0]

            # --- EV battery state / SOC (protocol 1.6+) ---
            if reg.reg_ev_battery_state:
                r = await client.read_holding_registers(
                    reg.reg_ev_battery_state, count=1, device_id=self._slave_id
                )
                if not r.isError():
                    data["ev_battery_state"] = r.registers[0]

            if reg.reg_soc:
                r = await client.read_holding_registers(
                    reg.reg_soc, count=1, device_id=self._slave_id
                )
                if not r.isError():
                    data["soc"] = r.registers[0]

            if not any(k in data for k in ("cp_status", "vehicle_state", "total_power", "session_energy")):
                raise UpdateFailed(
                    "Wallbox responded, but no supported registers were readable — "
                    "check protocol variant, register set and slave ID."
                )

            return data

        except UpdateFailed:
            raise
        except Exception as err:
            self._discard_client()
            raise UpdateFailed(f"Modbus communication error: {err}") from err

    async def _async_update_hcc3(self, client) -> dict[str, Any]:
        """Fetch data from a Mennekes HCC3 wallbox (input registers, unit 0xFF)."""
        reg = self._registers
        data: dict[str, Any] = {}
        start = reg.reg_hcc3_input_start
        count = reg.hcc3_input_count
        if not start or not count:
            raise UpdateFailed("HCC3 register map is not configured")

        r = await client.read_input_registers(start, count=count, device_id=self._slave_id)
        if r is None or r.isError() or len(r.registers) < count:
            raise UpdateFailed("HCC3 input registers 0x0302..0x0310 are not readable")

        regs = r.registers
        raw_cp_state = regs[0]   # 0x0302 CP State
        raw_error = regs[2]      # 0x0304 HCC3 Error Code
        raw_state = regs[3]      # 0x0305 AMTRON State

        data["error_codes"] = [raw_error]
        data["hcc3_cp_state"] = raw_cp_state
        data["hcc3_amtron_state"] = raw_state
        data["hcc3_error_code"] = raw_error

        # Map HCC3 states onto the canonical values used by the entities.
        data["vehicle_state"] = {
            1: 1, 2: 1,  # A1/A2 -> not connected
            3: 2, 4: 2,  # B1/B2 -> connected
            5: 3, 6: 3,  # C1/C2 -> charging
            7: 4, 8: 4,  # D1/D2 -> charging/ventilation
        }.get(raw_cp_state, 0)
        data["cp_status"] = {
            0: 1,  # Idle -> available
            1: 2,  # Standby Authorize -> preparing
            2: 2,  # Standby Connect -> preparing
            3: 3,  # Charging
            4: 4,  # Paused -> suspended_evse
            5: 6,  # Terminated -> finishing
            6: 9,  # Error -> faulted
        }.get(raw_state, 0)
        data["cp_availability"] = 0 if raw_state == 6 else 1

        # UINT32 values are low word first on HCC3.
        session_wh = _to_uint32_le(regs[11], regs[12])      # 0x030D/0x030E
        data["session_energy"] = round(session_wh / 1000.0, 3)
        data["total_power"] = _to_uint32_le(regs[13], regs[14])  # 0x030F/0x0310 [W]

        if reg.reg_hems_current_limit:
            rr = await client.read_holding_registers(
                reg.reg_hems_current_limit, count=1, device_id=self._slave_id
            )
            if rr is not None and not rr.isError() and len(rr.registers) >= 1:
                data["hems_current_limit"] = rr.registers[0]

        return data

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
