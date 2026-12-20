"""Constants for the Amtron Wallbox integration."""

from __future__ import annotations

from dataclasses import dataclass, field

DOMAIN = "amtron_wallbox"
MANUFACTURER = "Mennekes"
MODEL = "AMTRON"

# Configuration keys
CONF_HOST = "host"
CONF_MODBUS_PORT = "modbus_port"
CONF_MODBUS_SLAVE_ID = "modbus_slave_id"
CONF_SCAN_INTERVAL = "scan_interval"
CONF_PROTOCOL_VARIANT = "protocol_variant"

# Defaults
DEFAULT_MODBUS_PORT = 502
DEFAULT_MODBUS_SLAVE_ID = 1
DEFAULT_SCAN_INTERVAL = 30
MODBUS_CONNECT_TIMEOUT = 5

# Protocol variants
PROTOCOL_V15 = "v1.5"
PROTOCOL_BENDER_OCCI = "bender_omcci"
PROTOCOL_HCC3 = "mennekes_hcc3"
DEFAULT_PROTOCOL_VARIANT = PROTOCOL_V15

PROTOCOL_VARIANTS = [PROTOCOL_V15, PROTOCOL_BENDER_OCCI, PROTOCOL_HCC3]

PROTOCOL_VARIANT_LABELS = {
    PROTOCOL_V15: "AMTRON v1.5 (4You 400/500, 4Business 600/700)",
    PROTOCOL_BENDER_OCCI: "Bender OMCCI (4You 510/560 C2, 4Business C2)",
    PROTOCOL_HCC3: "Mennekes HCC3 (Xtra/Premium, SW 1.13, Unit 255)",
}


@dataclass(frozen=True)
class ModbusRegisterMap:
    """Defines the Modbus register map for a protocol variant."""

    # Identification & protocol detection (0 = not supported by this variant)
    reg_protocol_version: int = 0
    reg_device_id: int = 0
    reg_charge_point_model: int = 0
    reg_firmware_version: int = 100

    # Status registers
    reg_cp_status: int = 104
    reg_error_code_1: int = 105
    reg_vehicle_state: int = 122
    reg_cp_availability: int = 124
    reg_relay_state: int = 0
    reg_safe_current: int = 131
    reg_comm_timeout: int = 132

    # Meter registers (int32, 2 registers each, high word first)
    reg_meter_block_start: int = 200
    meter_block_count: int = 28  # registers 200-227

    # Charging session registers
    reg_signaled_current: int = 706
    reg_max_current_ev: int = 715
    reg_session_energy: int = 716
    reg_session_duration: int = 718

    # HEMS registers
    reg_hems_current_limit: int = 2000
    reg_hems_current_limit_01a: int = 2001
    reg_hems_power_limit: int = 2002
    reg_hems_config: int = 2010

    # Phase switch registers
    reg_phase_switch_mode: int = 2020
    reg_assigned_phases: int = 0

    # Additional registers (protocol 1.6+, 0 = not supported by this variant)
    reg_ev_battery_state: int = 0
    reg_smart_vehicle_detected: int = 0
    reg_soc: int = 0

    # HCC3: input register block (function 0x04) and charge-control holding register
    reg_hcc3_input_start: int = 0
    hcc3_input_count: int = 0
    reg_charge_control: int = 0

    # Value mappings
    phase_switch_mode_map: dict[int, str] = field(default_factory=dict)


# --- Protocol Variant: v1.5 (original implementation) ---
REGISTER_MAP_V15 = ModbusRegisterMap(
    reg_hems_current_limit=2000,
    reg_hems_current_limit_01a=2001,
    reg_hems_power_limit=2002,
    reg_hems_config=2010,
    reg_phase_switch_mode=2020,
    phase_switch_mode_map={
        0: "auto",
        1: "single_phase",
        2: "three_phase",
    },
)

# --- Protocol Variant: Bender OMCCI (4You 510/560 C2) ---
# Based on evcc source: https://github.com/evcc-io/evcc/blob/master/charger/bender.go
REGISTER_MAP_BENDER_OCCI = ModbusRegisterMap(
    reg_protocol_version=120,
    reg_device_id=141,
    reg_charge_point_model=142,
    reg_firmware_version=100,
    reg_cp_status=104,
    reg_vehicle_state=122,
    reg_relay_state=140,
    reg_meter_block_start=200,
    meter_block_count=28,
    reg_signaled_current=706,
    reg_max_current_ev=715,
    reg_session_energy=716,
    reg_session_duration=718,
    # HEMS: 1000=legacy (A), 2001=protocol 1.5+ (0.1A), 2002=power (W)
    reg_hems_current_limit=1000,
    reg_hems_current_limit_01a=2001,
    reg_hems_power_limit=2002,
    reg_hems_config=2010,
    reg_phase_switch_mode=2020,
    reg_assigned_phases=2023,
    reg_ev_battery_state=730,
    reg_smart_vehicle_detected=740,
    reg_soc=2200,
    # evcc: 0=1p only, 1=3p only, 2=dynamic, 3=only without EV
    phase_switch_mode_map={
        0: "single_phase_only",
        1: "three_phase_only",
        2: "dynamic",
        3: "without_ev",
    },
)

# --- Protocol Variant: Mennekes HCC3 (older Xtra/Premium, SW 1.13) ---
# Official doc: Description Modbus_AMTRON HCC3 v01 2021-06-25.
# Unit identifier is 0xFF (255). Status/meter values are INPUT registers
# (function 0x04) at 0x0302..0x0310; current limit and charge control are
# HOLDING registers (function 0x03/0x06) at 0x0400/0x0401.
REGISTER_MAP_HCC3 = ModbusRegisterMap(
    reg_cp_status=0,
    reg_vehicle_state=0,
    reg_cp_availability=0,
    reg_safe_current=0,
    reg_meter_block_start=0,
    meter_block_count=0,
    reg_signaled_current=0,
    reg_max_current_ev=0,
    reg_session_energy=0,
    reg_session_duration=0,
    reg_hems_current_limit=0x0400,  # Customer Current Limitation [A]
    reg_phase_switch_mode=0,
    reg_hcc3_input_start=0x0302,  # CP State .. Actual power consumption
    hcc3_input_count=15,  # 0x0302..0x0310 inclusive
    reg_charge_control=0x0401,  # 1=Pause, 2=Continue, 3=Terminate, 4=Start
    phase_switch_mode_map={},
)

REGISTER_MAPS: dict[str, ModbusRegisterMap] = {
    PROTOCOL_V15: REGISTER_MAP_V15,
    PROTOCOL_BENDER_OCCI: REGISTER_MAP_BENDER_OCCI,
    PROTOCOL_HCC3: REGISTER_MAP_HCC3,
}


def get_register_map(variant: str) -> ModbusRegisterMap:
    """Get the register map for a protocol variant."""
    return REGISTER_MAPS.get(variant, REGISTER_MAP_V15)


# CP Status mapping (IEC 61851) - same for both variants
CP_STATUS_MAP = {
    0: "unknown",
    1: "available",
    2: "preparing",
    3: "charging",
    4: "suspended_evse",
    5: "suspended_ev",
    6: "finishing",
    7: "reserved",
    8: "unavailable",
    9: "faulted",
}

# Vehicle state mapping (IEC 61851 control pilot states A-E) - same for both variants
VEHICLE_STATE_MAP = {
    1: "a_not_connected",
    2: "b_connected",
    3: "c_charging",
    4: "d_charging_ventilation",
    5: "e_error",
}

# Mennekes device IDs (register 141)
MENNEKES_DEVICE_IDS = ["AM", "LK", "VI"]  # Mennekes, Kostal, Viessmann
