# RadiaCode Radmon

A Python service that bridges RadiaCode radiation detectors with the Radmon.org radiation monitoring network. This service continuously reads data from your RadiaCode-101/102/103 device and uploads measurements to Radmon.org for public radiation monitoring.

## Features

- 📊 Real-time data collection from RadiaCode devices via USB or Bluetooth
- 🌐 Automatic data upload to Radmon.org every 60 seconds
- 🖥️ Local web interface for live data visualization (http://localhost:8102)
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
- `--listen-host HOST` - Web server host (default: 0.0.0.0)
- `--listen-port PORT` - Web server port (default: 8102)

## Web Interface

Access the local web interface at [http://localhost:8102](http://localhost:8102) to view:
- Real-time count rate graph
- Dose rate measurements
- Spectrum visualization
- Device statistics

## Architecture

The service consists of several components:

- **RadiaCodeManager**: Handles device communication and data collection
- **RadmonUploader**: Manages data upload to Radmon.org
- **WebServer**: Provides local web interface and WebSocket real-time updates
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