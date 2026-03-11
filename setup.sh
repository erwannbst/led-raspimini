#!/bin/bash
# Raspberry Pi setup for the WS2812B LED tide display.

set -e

echo "=== Tide LED Display — Pi Setup ==="
echo ""

echo "Updating packages…"
sudo apt update

echo "Installing system dependencies…"
sudo apt install -y python3 python3-pip python3-venv python3-dev \
                    gcc make build-essential git scons swig

echo "Creating virtual environment…"
python3 -m venv venv
source venv/bin/activate

echo "Installing Python packages…"
pip install -r requirements.txt

echo "Enabling SPI…"
sudo raspi-config nonint do_spi 0

echo ""
echo "Done! Next steps:"
echo "  1. Copy .env.example to .env and set your TIDE_API_KEY"
echo "  2. Run the LED test:   sudo venv/bin/python simple_led_test.py"
echo "  3. Run the display:    sudo venv/bin/python tide_led_display.py"
