# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Development Commands

### Install dependencies
```bash
poetry install
```

### Run the application
```bash
poetry run radiacode_radmon --radmon-user your_username --radmon-password your_password
```

Additional runtime options:
- `--bluetooth-mac`: Bluetooth MAC address of the RadiaCode device
- `--listen-host`: Host to listen on for web server (default: 0.0.0.0)
- `--listen-port`: Port to listen on for web server (default: 8102)

### Development tools
```bash
# Install development dependencies
poetry install --with dev

# Run linters
poetry run ruff check .
poetry run mypy .

# Format code
poetry run ruff format .
```

## Architecture Overview

The application is a RadiaCode to Radmon.org and Home Assistant bridge service:

### Core Modules

1. **main.py**: Main service implementation that:
   - Connects to RadiaCode device (USB or Bluetooth)
   - Continuously reads radiation data from the device
   - Uploads readings to Radmon.org every 60 seconds
   - Publishes data to Home Assistant via MQTT every 10 seconds
   - Converts RadiaCode count rate (counts/second) to CPM for compatibility

2. **mqtt_homeassistant.py**: MQTT Home Assistant integration module:
   - Manages connection to MQTT broker
   - Implements Home Assistant MQTT Discovery protocol
   - Auto-creates sensor entities in Home Assistant
   - Publishes real-time radiation data (CPM, dose rate, count rate, etc.)

### Service Integration

The application runs as a systemd service with automatic device detection:

- **radiacode-radmon@.service**: Main systemd service file that runs the Python application
- **radiacode-radmon-restart@.service**: Helper service for restarting on device connection
- **99-radiacode-radmon.rules**: Udev rules that:
  - Set USB permissions for RadiaCode devices (vendor: 0483, product: f123)
  - Auto-start service when device is connected
  - Auto-stop service when device is disconnected

### Configuration

Service configuration is managed through:
- **service.conf**: Environment file with configuration variables:
  - RADMON_USER, RADMON_PASSWORD for Radmon.org
  - MQTT_BROKER, MQTT_PORT, MQTT_USERNAME, MQTT_PASSWORD for Home Assistant
  - BLUETOOTH_MAC for Bluetooth connection
- **service.conf.example**: Template configuration file with all options

### Installation

The **install-service.sh** script handles the complete installation:
- Installs Python dependencies via Poetry
- Copies systemd service files to /etc/systemd/system/
- Installs udev rules to /etc/udev/rules.d/
- Creates initial service.conf from template

## Important Notes

- The application uses Poetry for dependency management
- No test suite currently exists in the repository
- The service is configured for user 'ian' in the udev rules (hardcoded)
- Web interface mentioned in arguments is not implemented yet
- Service runs with security hardening (read-only home, private tmp, etc.)
- MQTT/Home Assistant integration is optional and configured via environment variables
- Home Assistant sensors are auto-discovered via MQTT Discovery protocol