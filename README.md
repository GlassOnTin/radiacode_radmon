# RadiaCode Radmon

A Python service that bridges RadiaCode radiation detectors with the Radmon.org radiation monitoring network. This service continuously reads data from your RadiaCode-101/102/103 device and uploads measurements to Radmon.org for public radiation monitoring.

## Features

- 📊 Real-time data collection from RadiaCode devices via USB or Bluetooth
- 🌐 Automatic data upload to Radmon.org every 60 seconds
- 🏠 Home Assistant integration via MQTT with auto-discovery
- 🖥️ Local web interface for live data visualization (http://localhost:8102) *(planned)*
- 🔄 Automatic service management via udev rules (auto-start on device connection)
- 📈 Support for spectrum data and dose rate measurements
- 🔌 Systemd service integration for reliable operation

## Requirements

- Python 3.9 or later
- RadiaCode-101, RadiaCode-102, or RadiaCode-103 device
- Linux system with systemd (tested on Ubuntu/Debian)
- Radmon.org account with data sending password

## Installation

### Quick Install

1. Clone the repository:
```bash
git clone https://github.com/GlassOnTin/radiacode_radmon.git
cd radiacode_radmon
```

2. Install the service:
```bash
sudo ./install-service.sh
```

3. Configure your Radmon.org credentials:
```bash
cp service.conf.example service.conf
nano service.conf  # Edit with your Radmon username and data sending password
```

### Manual Installation

1. Install Python dependencies:
```bash
pip install poetry
poetry install
```

2. Install systemd services:
```bash
sudo cp radiacode-radmon@.service /etc/systemd/system/
sudo cp radiacode-radmon-restart@.service /etc/systemd/system/
sudo systemctl daemon-reload
```

3. Install udev rules for automatic device detection:
```bash
sudo cp 99-radiacode-radmon.rules /etc/udev/rules.d/
sudo udevadm control --reload-rules
```

## Configuration

### Radmon.org Setup

1. Create an account at [radmon.org](https://radmon.org)
2. Set up your station and note your username (station ID)
3. Generate a "data sending password" in your account settings
4. Set your conversion factor to **0.0065** (or 154 CPM per µSv/h) for RadiaCode devices

### Service Configuration

Edit `service.conf` with your credentials:

```bash
# Radmon.org credentials
RADMON_USER=your_station_name
RADMON_PASSWORD=your_data_sending_password

# Optional: For Bluetooth connection
# BLUETOOTH_MAC=00:00:00:00:00:00

# Optional: Home Assistant MQTT integration
# MQTT_BROKER=192.168.1.100
# MQTT_PORT=1883
# MQTT_USERNAME=mqtt_user
# MQTT_PASSWORD=mqtt_pass
# MQTT_DEVICE_NAME=RadiaCode
```

## Usage

### Automatic Operation

Once installed, the service will:
- Start automatically when you plug in your RadiaCode device
- Stop when you unplug the device
- Upload readings to Radmon.org every 60 seconds

### Manual Control

```bash
# Start the service
sudo systemctl start radiacode-radmon@$USER.service

# Stop the service
sudo systemctl stop radiacode-radmon@$USER.service

# View service status
systemctl status radiacode-radmon@$USER.service

# View logs
journalctl -u radiacode-radmon@$USER.service -f
```

### Command Line Usage

For testing or manual operation:

```bash
poetry run radiacode_radmon --radmon-user YOUR_USERNAME --radmon-password YOUR_PASSWORD
```

Additional options:
- `--bluetooth-mac MAC_ADDRESS` - Use Bluetooth connection instead of USB
- `--mqtt-broker BROKER` - MQTT broker hostname/IP for Home Assistant
- `--mqtt-port PORT` - MQTT broker port (default: 1883)
- `--mqtt-username USERNAME` - MQTT authentication username
- `--mqtt-password PASSWORD` - MQTT authentication password
- `--mqtt-device-name NAME` - Device name for Home Assistant (default: RadiaCode)
- `--listen-host HOST` - Web server host (default: 0.0.0.0) *(not implemented)*
- `--listen-port PORT` - Web server port (default: 8102) *(not implemented)*

## Web Interface

Access the local web interface at [http://localhost:8102](http://localhost:8102) to view:
- Real-time count rate graph
- Dose rate measurements
- Spectrum visualization
- Device statistics

## Home Assistant Integration

### MQTT Setup

1. **Install MQTT Broker** (if not already installed):
   - Mosquitto is recommended: `sudo apt install mosquitto mosquitto-clients`
   - Or use the Mosquitto add-on in Home Assistant OS

2. **Configure MQTT in Home Assistant**:
   - Add MQTT integration via Settings → Devices & Services
   - Enter your MQTT broker details

3. **Configure the Service**:
   Add MQTT settings to your `service.conf`:
   ```bash
   MQTT_BROKER=192.168.1.100  # Your MQTT broker IP
   MQTT_PORT=1883
   MQTT_USERNAME=mqtt_user     # If authentication is required
   MQTT_PASSWORD=mqtt_pass     # If authentication is required
   MQTT_DEVICE_NAME=RadiaCode  # Name shown in Home Assistant
   ```

4. **Restart the Service**:
   ```bash
   sudo systemctl restart radiacode-radmon@$USER.service
   ```

### Auto-Discovery

The service automatically publishes MQTT Discovery messages, creating the following sensors in Home Assistant:

- **RadiaCode CPM** - Counts per minute (radiation level)
- **RadiaCode Dose Rate** - Dose rate in µSv/h
- **RadiaCode Count Rate** - Counts per second
- **RadiaCode Total Counts** - Cumulative count
- **RadiaCode Measurement Duration** - Time since measurement start
- **RadiaCode Last Update** - Timestamp of last reading

Sensors will appear automatically in Home Assistant under the MQTT integration.

### Home Assistant Dashboard

Example Lovelace card configuration:

```yaml
type: entities
title: Radiation Monitor
entities:
  - entity: sensor.radiacode_cpm
    name: Radiation Level
    icon: mdi:radioactive
  - entity: sensor.radiacode_dose_rate
    name: Dose Rate
    icon: mdi:radioactive-circle
  - entity: sensor.radiacode_last_update
    name: Last Update
```

## Architecture

The service consists of several components:

- **Main Service**: Handles device communication and data routing
- **Radmon Uploader**: Uploads data to Radmon.org every 60 seconds
- **MQTT Publisher**: Sends real-time data to Home Assistant via MQTT
- **Systemd Service**: Ensures reliable operation and automatic startup
- **Udev Rules**: Detect device connection/disconnection events

## Troubleshooting

### Device Not Detected

Ensure your user is in the `plugdev` group:
```bash
sudo usermod -a -G plugdev $USER
# Log out and back in for changes to take effect
```

### Service Not Starting

Check the service logs:
```bash
journalctl -u radiacode-radmon@$USER.service -n 50
```

### USB Permission Issues

The udev rules should handle permissions, but if you have issues:
```bash
sudo chmod 666 /dev/bus/usb/XXX/YYY  # Replace with your device path
```

### No Data on Radmon.org

1. Verify your credentials in `service.conf`
2. Check that the service is running
3. Ensure your Radmon.org account is active
4. Wait at least 60 seconds for the first upload

## Development

### Running Tests

```bash
poetry run pytest
```

### Code Quality

```bash
poetry run ruff check .
poetry run mypy .
```

### Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Acknowledgments

- [RadiaCode](https://www.radiacode.com/) for the excellent radiation detectors
- [Radmon.org](https://radmon.org/) for the public radiation monitoring network
- [Maxim Andreev](https://github.com/cdump/radiacode) for the original radiacode Python library

## Support

For issues and questions:
- Open an issue on [GitHub](https://github.com/GlassOnTin/radiacode_radmon/issues)
- Check existing issues for solutions
- Include service logs when reporting problems