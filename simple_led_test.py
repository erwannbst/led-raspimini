#!/usr/bin/env python3
"""
Simple LED Test - Middle 4 Columns
"""

import time
from rpi_ws281x import PixelStrip, Color
import signal
import sys

# LED matrix configurationr
LED_COUNT = 256  # 8x32 = 256 LEDs
LED_PIN = 18
LED_BRIGHTNESS = 100

def signal_handler(sig, frame):
    print('\nShutting down...')
    clear_all()
    sys.exit(0)

def clear_all():
    for i in range(LED_COUNT):
        strip.setPixelColor(i, Color(0, 0, 0))
    strip.show()

blue = Color(55, 0, 255)
yellow = Color(255, 196, 0)

def main():
    global strip
    print("=== Middle 4 Columns Test ===")
    print("Lighting up the middle 4 columns (columns 2-5) in yellow")
    
    signal.signal(signal.SIGINT, signal_handler)
    
    # Initialize LED strip
    strip = PixelStrip(LED_COUNT, LED_PIN, 800000, 10, False, LED_BRIGHTNESS, 0)
    strip.begin()
    
    try:
        clear_all()
        
        # Calculate middle 4 columns for 8x32 matrix
        # Columns 2, 3, 4, 5 (middle of 8 columns: 0-7)
        start_col = 1
        end_col = 6
        
        print(f"Lighting columns {start_col} to {end_col}...")
        
        for row in range(32):  # All 32 rows
            for col in range(start_col, end_col + 1):
                led_index = row * 8 + col
                strip.setPixelColor(led_index, yellow)  # Yellow
                print(f"Row {row}, Col {col} = LED {led_index}")
        
        strip.show()
        print(f"\nMiddle 4 columns lit up (columns {start_col} to {end_col})")
        print("This should show 4 vertical yellow lines in the middle of your matrix")
        print("Press Ctrl+C to stop")
        
        while True:
            time.sleep(1)
            
    except KeyboardInterrupt:
        print("\nStopping...")
    finally:
        clear_all()
        print("All LEDs cleared")

if __name__ == '__main__':
    main()