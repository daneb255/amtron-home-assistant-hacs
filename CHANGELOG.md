# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added
- **Bender OMCCI protocol variant** for AMTRON 4You 510/560 C2 and 4Business C2 models
  - Protocol detection (registers 120, 141, 142)
  - Correct HEMS registers (1000/2001 instead of 2000)
  - Correct phase switch mode values (0=1p, 1=3p, 2=dynamic, 3=without EV)
  - Additional registers: relay state (140), assigned phases (2023), SOC (2200)
- Protocol variant selector in config flow and options
- Runtime register resolution in number, select, and switch platforms
- One-time wallbox setup documentation (web interface, Modbus TCP activation)
- GitHub Actions workflows (hassfest, HACS validation, release drafter)
- Issue templates (bug report, feature request, question)
- Pull request template
- CONTRIBUTING.md with development guidelines
- CODE_OF_CONDUCT.md (Contributor Covenant 2.1)
- SECURITY.md with vulnerability reporting process
- CHANGELOG.md
- Dependabot configuration
- Professional README with badges and comprehensive documentation

### Changed
- `const.py`: Refactored to use `ModbusRegisterMap` dataclass with two protocol variants
- `coordinator.py`: Uses dynamic register map instead of hardcoded constants
- `number.py`, `select.py`, `switch.py`: Resolve registers at runtime from coordinator
- README: Added protocol variant documentation, one-time setup guide, troubleshooting

## [1.0.0] - 2026-05-24

### Added
- Initial release
- Modbus TCP integration for Mennekes AMTRON wallboxes
- 22 sensors: voltage, current, power, energy per phase and totals
- Charging status and vehicle state (IEC 61851 CP states A-E)
- 4 binary sensors: charging active, vehicle connected, error, CP available
- Controls: charging switch, HEMS current limit, safe current, phase switch mode
- Config flow with UI-based setup (no YAML required)
- German and English translations
- HACS compatibility (hacs.json, manifest.json)

### Technical Details
- Uses Modbus protocol v1.5 register map
- Default Modbus port: 502, slave ID: 1
- Configurable scan interval (5-3600 seconds)
- Supports AMTRON 4You 400/500, 4Business 600/700, Charge Control

[Unreleased]: https://github.com/daneb255/amtron-home-assistant-hacs/compare/v1.0.0...HEAD
[1.0.0]: https://github.com/daneb255/amtron-home-assistant-hacs/releases/tag/v1.0.0
