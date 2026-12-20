# Amtron Wallbox for Home Assistant

[![HACS](https://img.shields.io/badge/HACS-Custom-orange.svg)](https://github.com/hacs/integration)
[![Home Assistant](https://img.shields.io/badge/Home%20Assistant-2024.1%2B-blue.svg)](https://www.home-assistant.io/)
[![License](https://img.shields.io/github/license/daneb255/amtron-home-assistant-hacs)](LICENSE)
[![GitHub release](https://img.shields.io/github/v/release/daneb255/amtron-home-assistant-hacs)](https://github.com/daneb255/amtron-home-assistant-hacs/releases)
[![GitHub issues](https://img.shields.io/github/issues/daneb255/amtron-home-assistant-hacs)](https://github.com/daneb255/amtron-home-assistant-hacs/issues)
[![hassfest](https://github.com/daneb255/amtron-home-assistant-hacs/actions/workflows/hassfest.yaml/badge.svg)](https://github.com/daneb255/amtron-home-assistant-hacs/actions/workflows/hassfest.yaml)
[![HACS Action](https://github.com/daneb255/amtron-home-assistant-hacs/actions/workflows/validate.yaml/badge.svg)](https://github.com/daneb255/amtron-home-assistant-hacs/actions/workflows/validate.yaml)

A custom integration for **Mennekes AMTRON wallboxes** that connects via **Modbus TCP** — fully local, no cloud, no login required.

> **Note:** Modbus TCP has no authentication. The integration itself needs no password — only the one-time wallbox setup (enabling Modbus TCP) requires web interface access.

---

## Features

- **22 sensors** — voltage, current, power, and energy per phase plus totals
- **Charging status & vehicle state** — IEC 61851 Control Pilot states A–E
- **4 binary sensors** — charging active, vehicle connected, error, charge point available
- **Controls** — start/stop charging, HEMS current limit, safe current, phase switching
- **Two protocol variants** — for older (v1.5) and newer C2 (Bender OMCCI) models
- **UI-based configuration** — no YAML required
- **German & English** — full translation support

## Supported Models & Protocol Variants

The integration supports two protocol variants, selectable during configuration:

| Variant | Models | Description |
|---------|--------|-------------|
| **AMTRON v1.5** | 4You 400/500, 4Business 600/700, Charge Control | Original Mennekes Modbus v1.5 register set |
| **Bender OMCCI** | 4You 510/560 **C2**, 4Business **C2** | Bender/OMCCI register set (based on [evcc](https://github.com/evcc-io/evcc)) |
| **Mennekes HCC3** | Older Xtra/Premium with HCC3 (SW 1.13) | Official HCC3 map: input registers `0x0302..0x0310`, holding `0x0400/0x0401`, unit `0xFF` (255) |

> **Not sure which variant?** If the model ends in **C2** (e.g., `4You 510 11 C2`), use **Bender OMCCI**. If the web interface shows **Unit ID 0xFF/255** and an HCC3 service interface, use **Mennekes HCC3**. Otherwise use **AMTRON v1.5**.

## Requirements

- Home Assistant **2024.1.0** or higher
- [HACS](https://hacs.xyz/) installed
- **Modbus TCP enabled** on the wallbox (see one-time setup below)
- The wallbox allows **only one Modbus TCP connection at a time** — ensure no other system (e.g., energy management, evcc) holds the connection

## One-Time Wallbox Setup (Web Interface)

Before adding the integration in Home Assistant, you need to enable Modbus TCP on the wallbox. This is a **one-time setup** via the wallbox web interface:

1. Open `http://<wallbox-ip>` in your browser
2. Log in with the **operator** account (default: `operator` / `yellow_zone`) or your installer password
3. Navigate to **Settings → Network → External Energy Management**
4. Enable **Modbus TCP**
5. Select the correct **register set**:
   - For **v1.5** models: Select **"MENNEKES"**
   - For **C2** models: Select **"Bender"** or **"OMCCI"** (NOT "Phoenix")
   - For **HCC3** models: enable the Modbus TCP server in the service interface and use **Unit ID `0xFF`/`255`**. The HCC3 Modbus server is not active in operation modes **Energy Manager** or **SCU**.
6. Note the **Slave ID** shown (`1` for many v1.5/C2 models, `255`/`0xFF` for HCC3)
7. Save and restart the wallbox if prompted

> **Security note:** Modbus TCP has no authentication. Once enabled, any device on the network can read/write to the wallbox. Keep your wallbox on a trusted, isolated network segment.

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
4. Fill in the connection details:

| Field | Default | Description |
|-------|---------|-------------|
| Host | — | IP address or hostname of the wallbox |
| Protocol Variant | `v1.5` | Select **Bender OMCCI** for C2 models, **AMTRON v1.5** for older models |
| Modbus Port | `502` | TCP port for Modbus communication |
| Slave ID | `1` | Modbus slave/unit ID (check web interface — some C2 models use `255`) |
| Scan Interval | `30` | Polling interval in seconds (5–3600) |

> **No password needed.** Modbus TCP does not use authentication. The integration only needs the IP address, port, and slave ID.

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
| `phase_switch_mode` | Select | Phase switching (values vary by protocol variant) |

### Phase Switch Mode Values

The available options depend on the selected protocol variant:

| v1.5 Variant | Bender OMCCI Variant |
|--------------|---------------------|
| Auto | Single Phase Only |
| Single Phase | Three Phase Only |
| Three Phase | Dynamic |
| | Only Without EV |

## Modbus Registers (Reference)

### Common Registers (both variants)

| Register | Description |
|----------|-------------|
| 104 | CP Status |
| 105–112 | Error Codes |
| 122 | Vehicle State |
| 200–227 | Meter Block (voltage, current, power, energy) |
| 706 | Signaled Current |
| 715 | Max Current EV |
| 716–719 | Session Energy & Duration |

### v1.5 Variant Specific

| Register | Description |
|----------|-------------|
| 124 | CP Availability |
| 131 | Safe Current |
| 2000 | HEMS Current Limit |
| 2020 | Phase Switch Mode (0=auto, 1=1p, 2=3p) |

### Bender OMCCI Variant Specific

| Register | Description |
|----------|-------------|
| 120 | Protocol Version |
| 140 | Relay State |
| 141 | Device ID ("AM"=Mennekes) |
| 142 | ChargePoint Model |
| 1000 | HEMS Current Limit (legacy) |
| 2001 | HEMS Current Limit (0.1A, protocol 1.5+) |
| 2020 | Phase Switch Mode (0=1p, 1=3p, 2=dynamic, 3=without EV) |
| 2023 | Assigned Phases |
| 2200 | SOC (protocol 1.6+) |

Register documentation: [Mennekes Modbus TCP Specification](https://update.mennekes.de/hcc3/1.13/Description%20Modbus_AMTRON%20HCC3_v01_2021-06-25_en.pdf) and [evcc bender.go](https://github.com/evcc-io/evcc/blob/master/charger/bender.go)

## Troubleshooting

### "Failed to connect"

- Verify Modbus TCP is enabled on the wallbox (see one-time setup above)
- Ensure no other system holds the Modbus connection (the wallbox allows only **one** client) — check for evcc, energy managers, or other HA instances
- Check IP address and port (default: `502`)
- Verify the **Slave ID** matches your wallbox configuration (`1` or `255`)
- Verify firewall rules between Home Assistant and the wallbox

### Sensors show "unavailable"

- The wallbox dropped the Modbus connection — check for competing clients
- Reload the integration (Settings → Devices & Services → Amtron Wallbox → ⋮ → Reload)

### Wrong values or missing entities

- **Wrong protocol variant selected?** C2 models need **Bender OMCCI**, older models need **AMTRON v1.5**. Change it in the integration options.
- **Wrong register set on wallbox?** Check the web interface — C2 models need "Bender"/"OMCCI", not "Phoenix" or "HCC3".
- **Wrong Slave ID?** Check the web interface for the configured slave ID.

### Phase switching not working (C2 models)

- Some firmware versions (e.g., 1.5.22) have issues with phase switching — check the [evcc discussions](https://github.com/evcc-io/evcc/discussions) for known problems
- Ensure the register set is set to "Bender"/"OMCCI" in the wallbox web interface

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
- [evcc](https://github.com/evcc-io/evcc) — for the Bender OMCCI register documentation
- Mennekes for the AMTRON wallbox hardware and Modbus documentation
