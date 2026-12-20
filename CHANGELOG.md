# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added
- GitHub Actions workflows (hassfest, HACS validation, release drafter)
- Issue templates (bug report, feature request, question)
- Pull request template
- CONTRIBUTING.md with development guidelines
- CODE_OF_CONDUCT.md (Contributor Covenant 2.1)
- SECURITY.md with vulnerability reporting process
- CHANGELOG.md
- Dependabot configuration
- Professional README with badges and comprehensive documentation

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
