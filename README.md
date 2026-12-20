# Amtron Wallbox for Home Assistant

[![HACS](https://img.shields.io/badge/HACS-Custom-orange.svg)](https://github.com/hacs/integration)
[![Home Assistant](https://img.shields.io/badge/Home%20Assistant-2024.1%2B-blue.svg)](https://www.home-assistant.io/)
[![License](https://img.shields.io/github/license/daneb255/amtron-home-assistant-hacs)](LICENSE)
[![GitHub release](https://img.shields.io/github/v/release/daneb255/amtron-home-assistant-hacs)](https://github.com/daneb255/amtron-home-assistant-hacs/releases)
[![GitHub issues](https://img.shields.io/github/issues/daneb255/amtron-home-assistant-hacs)](https://github.com/daneb255/amtron-home-assistant-hacs/issues)
[![hassfest](https://github.com/daneb255/amtron-home-assistant-hacs/actions/workflows/hassfest.yaml/badge.svg)](https://github.com/daneb255/amtron-home-assistant-hacs/actions/workflows/hassfest.yaml)
[![HACS Action](https://github.com/daneb255/amtron-home-assistant-hacs/actions/workflows/validate.yaml/badge.svg)](https://github.com/daneb255/amtron-home-assistant-hacs/actions/workflows/validate.yaml)

A custom integration for **Mennekes AMTRON wallboxes** (4You, 4Business, Charge Control) that connects via **Modbus TCP** — fully local, no cloud required.

---

## Features

- **22 sensors** — voltage, current, power, and energy per phase plus totals
- **Charging status & vehicle state** — IEC 61851 Control Pilot states A–E
- **4 binary sensors** — charging active, vehicle connected, error, charge point available
- **Controls** — start/stop charging, HEMS current limit, safe current, phase switching
- **UI-based configuration** — no YAML required
- **German & English** — full translation support

## Supported Models

| Series | Models |
|--------|--------|
| AMTRON 4You | 400, 500 |
| AMTRON 4Business | 600, 700 |
| AMTRON Charge Control | Professional, Compact |

## Requirements

- Home Assistant **2024.1.0** or higher
- [HACS](https://hacs.xyz/) installed
- **Modbus TCP enabled** on the wallbox (Settings → Modbus TCP)
- The wallbox allows **only one Modbus TCP connection at a time** — ensure no other system (e.g., energy management) holds the connection

## Installation

### Via HACS (recommended)

1. Open **HACS** in Home Assistant
2. Go to **Integrations** → **⋮** → **Custom repositories**
3. Add this repository URL and select category **Integration**:
   ```
   https://github.com/daneb255/amtron-home-assistant-hacs
   ```
4. Click **Add** and install the integration
5. Restart Home Assistant

### Manual

1. Download the latest [release](https://github.com/daneb255/amtron-home-assistant-hacs/releases)
2. Extract the ZIP and copy `custom_components/amtron_wallbox/` to `config/custom_components/` in your Home Assistant installation
3. Restart Home Assistant

## Configuration

1. Go to **Settings** → **Devices & Services**
2. Click **+ Add Integration**
3. Search for **Amtron Wallbox**
4. Enter your wallbox IP address (default port: `502`, slave ID: `1`)

| Field | Default | Description |
|-------|---------|-------------|
| Host | — | IP address or hostname of the wallbox |
| Modbus Port | `502` | TCP port for Modbus communication |
| Slave ID | `1` | Modbus slave/unit ID |
| Scan Interval | `30` | Polling interval in seconds (5–3600) |

## Entities

### Sensors

| Entity | Description | Unit | Device Class |
|--------|-------------|------|--------------|
| `voltage_l1/l2/l3` | Voltage per phase | V | `voltage` |
| `current_l1/l2/l3` | Current per phase | A | `current` |
| `power_l1/l2/l3` | Power per phase | W | `power` |
| `total_power` | Total power | W | `power` |
| `energy_l1/l2/l3` | Energy per phase (cumulative) | kWh | `energy` |
| `total_energy` | Total energy (cumulative) | kWh | `energy` |
| `session_energy` | Current session energy | kWh | `energy` |
| `session_duration` | Current session duration | s | `duration` |
| `signaled_current` | Signaled charging current | A | `current` |
| `max_current_ev` | Maximum current (EV) | A | `current` |
| `safe_current` | Safe current | A | `current` |
| `hems_current_limit` | HEMS current limit | A | `current` |
| `cp_status` | Charging status (IEC 61851) | — | `enum` |
| `vehicle_state` | Vehicle state (CP A–E) | — | `enum` |

### Binary Sensors

| Entity | Description | Device Class |
|--------|-------------|--------------|
| `charging_active` | Charging in progress | `power` |
| `vehicle_connected` | Vehicle is connected | `connectivity` |
| `error_active` | Error state active | `problem` |
| `cp_available` | Charge point available | `connectivity` |

### Controls

| Entity | Type | Description |
|--------|------|-------------|
| `charging_switch` | Switch | Start/stop charging |
| `hems_current_limit` | Number | HEMS current limit (6–32 A) |
| `safe_current` | Number | Safe current (6–32 A) |
| `phase_switch_mode` | Select | Phase switching (Auto/1-phase/3-phase) |

## Modbus Registers (Reference)

This integration uses **Modbus protocol v1.5** as documented by Mennekes:

| Register | Description |
|----------|-------------|
| 104 | CP Status |
| 105–112 | Error Codes |
| 122 | Vehicle State |
| 124 | CP Availability |
| 131 | Safe Current |
| 132 | Communication Timeout |
| 200–227 | Meter Block (voltage, current, power, energy) |
| 706 | Signaled Current |
| 712 | Min Current Limit |
| 715 | Max Current EV |
| 716–719 | Session Energy & Duration |
| 2000 | HEMS Current Limit |
| 2010 | HEMS Config |
| 2020 | Phase Switch Mode |
| 2030 | Authorization Status |

Full register documentation: [Mennekes Modbus TCP Specification (PDF)](https://update.mennekes.de/hcc3/1.13/Description%20Modbus_AMTRON%20HCC3_v01_2021-06-25_en.pdf)

## Troubleshooting

### "Failed to connect"

- Verify Modbus TCP is enabled on the wallbox
- Ensure no other system holds the Modbus connection (the wallbox allows only **one** client)
- Check IP address and port (default: `502`)
- Verify firewall rules between Home Assistant and the wallbox

### Sensors show "unavailable"

- The wallbox dropped the Modbus connection — check for competing clients
- Reload the integration (Settings → Devices & Services → Amtron Wallbox → ⋮ → Reload)

### Wrong values

- Verify your wallbox firmware supports Modbus protocol v1.5
- Check that the slave ID matches your wallbox configuration (default: `1`)

## Contributing

Contributions are welcome! Please read [CONTRIBUTING.md](CONTRIBUTING.md) for details on how to submit pull requests, report issues, and contribute to this project.

## Security

See [SECURITY.md](SECURITY.md) for security policies and how to report vulnerabilities.

## License

MIT License — see [LICENSE](LICENSE)

## Acknowledgements

- [Home Assistant](https://www.home-assistant.io/) — the amazing open-source home automation platform
- [HACS](https://hacs.xyz/) — Home Assistant Community Store
- [pymodbus](https://github.com/pymodbus-dev/pymodbus) — Python Modbus library
- Mennekes for the AMTRON wallbox hardware and Modbus documentation
