#!/bin/bash

echo "Setting up WS2812B LED Matrix on Raspberry Pi Zero..."

# Update system
echo "Updating system packages..."
sudo apt update

# Install Python and pip if not already installed
echo "Installing Python dependencies..."
sudo apt install -y python3 python3-pip python3-dev

# Install required system libraries
echo "Installing system libraries..."
sudo apt install -y gcc make build-essential python3-dev git scons swig

# Install Python requirements
echo "Installing Python packages..."
pip3 install -r requirements.txt

# Enable SPI (required for LED control)
echo "Enabling SPI..."
sudo raspi-config nonint do_spi 0

echo ""
echo "Setup complete!"
echo ""
echo "To run the LED test:"
echo "  sudo python3 led_matrix_test.py"
echo ""
echo "Available options:"
echo "  -c, --count     Number of LEDs (default: 64)"
echo "  -b, --brightness Brightness 0-255 (default: 50)"
echo "  -t, --test      Test type: single, wipe, rainbow, breathing, matrix, all"
echo ""
echo "Examples:"
echo "  sudo python3 led_matrix_test.py -c 16 -b 30 -t rainbow"
echo "  sudo python3 led_matrix_test.py -c 8 -t single"
echo ""
echo "Note: Must run with sudo for GPIO access!" 