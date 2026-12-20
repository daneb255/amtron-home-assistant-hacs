# Security Policy

## Supported Versions

| Version | Supported          |
| ------- | ------------------ |
| 1.0.x   | :white_check_mark: |
| < 1.0   | :x:                |

## Reporting a Vulnerability

We take security seriously. If you discover a security vulnerability, please report it responsibly.

### Where to Report

**Please do NOT report security vulnerabilities through public GitHub issues.**

Instead, please report them via one of the following methods:

1. **GitHub Security Advisories** (preferred):
   - Go to the [Security tab](https://github.com/daneb255/amtron-home-assistant-hacs/security/advisories)
   - Click "Report a vulnerability"
   - Fill out the form with details

2. **Direct contact**: Open a private issue or contact the maintainer directly through GitHub.

### What to Include

Please include the following information:

- Type of vulnerability (e.g., command injection, credential exposure, etc.)
- Full path and line numbers of affected source code
- Step-by-step instructions to reproduce the issue
- Proof-of-concept or exploit code (if possible)
- Impact assessment (what an attacker could achieve)

### What to Expect

- **Acknowledgment**: Within 48 hours of your report
- **Initial assessment**: Within 7 days
- **Resolution timeline**: Depends on severity and complexity
- **Credit**: We will credit you in the security advisory (unless you prefer to remain anonymous)

### Security Best Practices for Users

1. **Network isolation**: Keep your wallbox on a dedicated IoT network segment
2. **Firewall rules**: Restrict access to the wallbox Modbus port (502) to only your Home Assistant instance
3. **No port forwarding**: Never expose the wallbox directly to the internet
4. **Firmware updates**: Keep your wallbox firmware up to date
5. **Strong credentials**: Use strong, unique passwords for your Home Assistant instance

## Known Security Considerations

- The integration communicates via **unencrypted Modbus TCP** — ensure your network is trusted
- The wallbox allows only **one Modbus client** at a time — this is a hardware limitation, not a security feature
- No authentication is used for Modbus TCP — network-level security is essential
