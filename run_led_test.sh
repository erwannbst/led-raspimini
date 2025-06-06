#!/bin/bash

# LED Matrix Test Launcher Script
# This script handles running the LED test with proper permissions and virtual environment

SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" &> /dev/null && pwd )"
VENV_PATH="$SCRIPT_DIR/venv"
LED_SCRIPT="$SCRIPT_DIR/led_matrix_test.py"

echo "WS2812B LED Matrix Test Launcher"
echo "================================"

# Check if virtual environment exists
if [ ! -d "$VENV_PATH" ]; then
    echo "Virtual environment not found at $VENV_PATH"
    echo "Please create a virtual environment first:"
    echo "  python3 -m venv venv"
    echo "  source venv/bin/activate"
    echo "  pip install rpi_ws281x"
    exit 1
fi

# Check if LED script exists
if [ ! -f "$LED_SCRIPT" ]; then
    echo "LED test script not found at $LED_SCRIPT"
    exit 1
fi

# Try different methods to run with proper permissions
echo "Attempting to run LED test with virtual environment..."

# Method 1: Use venv python directly with sudo
if sudo "$VENV_PATH/bin/python" "$LED_SCRIPT" "$@"; then
    echo "Test completed successfully!"
    exit 0
fi

echo "First method failed, trying alternative..."

# Method 2: Try with environment preservation
if sudo -E env PATH="$VENV_PATH/bin:$PATH" python3 "$LED_SCRIPT" "$@"; then
    echo "Test completed successfully!"
    exit 0
fi

echo "Alternative method failed."
echo ""
echo "Manual options:"
echo "1. Install system-wide (override protection):"
echo "   sudo pip3 install rpi_ws281x --break-system-packages"
echo ""
echo "2. Try apt package:"
echo "   sudo apt install python3-rpi-ws281x"
echo ""
echo "3. Run directly with venv python:"
echo "   sudo ./venv/bin/python led_matrix_test.py" 