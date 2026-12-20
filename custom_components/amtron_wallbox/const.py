"""Constants for the Amtron Wallbox integration."""

from __future__ import annotations

DOMAIN = "amtron_wallbox"
MANUFACTURER = "Mennekes"
MODEL = "AMTRON"

# Configuration keys
CONF_HOST = "host"
CONF_MODBUS_PORT = "modbus_port"
CONF_MODBUS_SLAVE_ID = "modbus_slave_id"
CONF_SCAN_INTERVAL = "scan_interval"

# Defaults
DEFAULT_MODBUS_PORT = 502
DEFAULT_MODBUS_SLAVE_ID = 1
DEFAULT_SCAN_INTERVAL = 30
MODBUS_CONNECT_TIMEOUT = 5

# Modbus register addresses (Protocol v1.5)
# Status registers
REG_CP_STATUS = 104
REG_ERROR_CODE_1 = 105
REG_VEHICLE_STATE = 122
REG_CP_AVAILABILITY = 124
REG_SAFE_CURRENT = 131
REG_COMM_TIMEOUT = 132
REG_OPERATOR_CURRENT_LIMIT = 134

# Meter registers 200-227 (int32, 2 registers each, high word first)
REG_ENERGY_L1 = 200
REG_ENERGY_L2 = 202
REG_ENERGY_L3 = 204
REG_POWER_L1 = 206
REG_POWER_L2 = 208
REG_POWER_L3 = 210
REG_CURRENT_L1 = 212  # mA
REG_CURRENT_L2 = 214
REG_CURRENT_L3 = 216
REG_TOTAL_ENERGY = 218
REG_TOTAL_POWER = 220
REG_VOLTAGE_L1 = 222
REG_VOLTAGE_L2 = 224
REG_VOLTAGE_L3 = 226
METER_BLOCK_COUNT = 28  # registers 200-227

# Charging session registers
REG_SIGNALED_CURRENT = 706
REG_MIN_CURRENT_LIMIT = 712
REG_MAX_CURRENT_EV = 715
REG_SESSION_ENERGY = 716
REG_SESSION_DURATION = 718

# Phase switch registers (v1.5)
REG_PHASE_SWITCH_MODE = 2020
REG_PHASE_SWITCH_PAUSE = 2021
REG_PHASE_SWITCH_STATUS = 2022
REG_ASSIGNED_PHASES = 2023

# HEMS registers (v1.5)
REG_HEMS_CURRENT_LIMIT = 2000
REG_HEMS_CURRENT_LIMIT_01A = 2001
REG_HEMS_POWER_LIMIT = 2002
REG_HEMS_CONFIG = 2010
REG_HEMS_COMM_STATUS = 2011
REG_HEMS_POWER_MIN = 2012
REG_HEMS_POWER_MAX = 2013
REG_AUTHORIZATION_STATUS = 2030

# CP Status mapping (IEC 61851)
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

# Vehicle state mapping (IEC 61851 control pilot states A-E)
VEHICLE_STATE_MAP = {
    1: "a_not_connected",
    2: "b_connected",
    3: "c_charging",
    4: "d_charging_ventilation",
    5: "e_error",
}

# Phase switch mode mapping
PHASE_SWITCH_MODE_MAP = {
    0: "auto",
    1: "single_phase",
    2: "three_phase",
}
