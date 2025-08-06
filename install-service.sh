#!/bin/bash

# Install script for radiacode_radmon systemd service and udev rules

set -e

echo "Installing radiacode_radmon service..."

# Check if running as root
if [ "$EUID" -ne 0 ]; then 
   echo "Please run as root (use sudo)"
   exit 1
fi

# Get the real user who called sudo
REAL_USER=${SUDO_USER:-$USER}
REAL_HOME=$(getent passwd "$REAL_USER" | cut -d: -f6)

# Install Python dependencies
echo "Installing Python dependencies..."
cd "$REAL_HOME/Code/radiacode_radmon"
sudo -u "$REAL_USER" /home/$REAL_USER/.local/bin/poetry install || sudo -u "$REAL_USER" poetry install

# Copy systemd service files
echo "Installing systemd service files..."
cp radiacode-radmon@.service /etc/systemd/system/
cp radiacode-radmon-restart@.service /etc/systemd/system/

# Copy udev rules
echo "Installing udev rules..."
cp 99-radiacode-radmon.rules /etc/udev/rules.d/

# Remove old radiacode-safecast rules if they exist
if [ -f /etc/udev/rules.d/99-radiacode-service.rules ]; then
    echo "Removing old radiacode-safecast udev rules..."
    rm /etc/udev/rules.d/99-radiacode-service.rules
fi

# Create service.conf if it doesn't exist
if [ ! -f "$REAL_HOME/Code/radiacode_radmon/service.conf" ]; then
    echo "Creating service.conf..."
    sudo -u "$REAL_USER" cp service.conf.example "$REAL_HOME/Code/radiacode_radmon/service.conf"
    echo ""
    echo "IMPORTANT: Edit $REAL_HOME/Code/radiacode_radmon/service.conf with your Radmon credentials"
fi

# Reload systemd and udev
echo "Reloading systemd and udev..."
systemctl daemon-reload
udevadm control --reload-rules
udevadm trigger

echo "Installation complete!"
echo ""
echo "To configure the service:"
echo "  1. Edit ~/Code/radiacode_radmon/service.conf with your Radmon credentials"
echo "  2. The service will start automatically when RadiaCode device is connected"
echo ""
echo "To manually start the service:"
echo "  sudo systemctl start radiacode-radmon@$REAL_USER.service"
echo ""
echo "To view service logs:"
echo "  journalctl -u radiacode-radmon@$REAL_USER.service -f"