#!/usr/bin/env python3
"""
Tide-based LED Display with Animation
Fetches current tide data and displays:
1. Smooth animation from yellow to blue (5 seconds)
2. Current tide color display (5 seconds)
3. Repeat cycle
"""

import time
import requests
import xml.etree.ElementTree as ET
from datetime import datetime
from rpi_ws281x import PixelStrip, Color
import signal
import sys
import math

# LED matrix configuration
LED_COUNT = 256  # 8x32 = 256 LEDs
LED_PIN = 18
LED_BRIGHTNESS = 100

# Tide configuration
TIDE_STATION = "9414290"  # San Francisco
TIDE_API_URL = "https://api.tidesandcurrents.noaa.gov/api/prod/datagetter"

# Tide level ranges (in feet above MLLW)
LOW_TIDE = 1.2    # Typical low tide level
HIGH_TIDE = 5.9   # Typical high tide level

# Animation configuration
ANIMATION_DURATION = 2.0  # seconds for yellow to blue transition
DISPLAY_DURATION = 10.0     # seconds to show actual tide color
UPDATE_INTERVAL = 60       # seconds between tide data updates

# Global variables
strip = None
current_tide_level = None
last_tide_update = 0

def signal_handler(sig, frame):
    print('\nShutting down...')
    clear_all()
    sys.exit(0)

def clear_all():
    """Clear all LEDs"""
    if strip:
        for i in range(LED_COUNT):
            strip.setPixelColor(i, Color(0, 0, 0))
        strip.show()

def get_current_tide():
    """Fetch current tide level from NOAA API"""
    try:
        params = {
            'date': 'latest',
            'station': TIDE_STATION,
            'product': 'water_level',
            'datum': 'MLLW',
            'time_zone': 'gmt',
            'units': 'english',
            'application': 'LEDTideDisplay',
            'format': 'xml'
        }
        
        response = requests.get(TIDE_API_URL, params=params, timeout=10)
        response.raise_for_status()
        
        # Parse XML response
        root = ET.fromstring(response.text)
        
        # Get the latest observation
        observations = root.find('observations')
        if observations is not None and len(observations) > 0:
            latest = observations[-1]  # Get last (most recent) observation
            tide_level = float(latest.get('v'))
            timestamp = latest.get('t')
            return tide_level, timestamp
        else:
            print("No tide data found in response")
            return None, None
            
    except requests.exceptions.RequestException as e:
        print(f"Error fetching tide data: {e}")
        return None, None
    except ET.ParseError as e:
        print(f"Error parsing XML response: {e}")
        return None, None
    except Exception as e:
        print(f"Unexpected error: {e}")
        return None, None

def interpolate_color(value, min_val, max_val, color1, color2):
    """Interpolate between two colors based on value"""
    if value <= min_val:
        return color1
    elif value >= max_val:
        return color2
    
    # Calculate interpolation factor (0.0 to 1.0)
    factor = (value - min_val) / (max_val - min_val)
    
    # Interpolate each color component
    r1, g1, b1 = color1
    r2, g2, b2 = color2
    
    r = int(r1 + (r2 - r1) * factor)
    g = int(g1 + (g2 - g1) * factor)
    b = int(b1 + (b2 - b1) * factor)
    
    return (r, g, b)

def tide_level_to_color(tide_level):
    """Convert tide level to RGB color"""
    # Yellow for low tide (255, 255, 0)
    # Blue for high tide (0, 0, 255)
    yellow = (255, 255, 0)
    blue = (0, 0, 255)
    
    return interpolate_color(tide_level, LOW_TIDE, HIGH_TIDE, yellow, blue)

def smooth_color_transition(progress):
    """Get color for animation progress (0.0 to 1.0)"""
    # Use smoother easing function for very natural animation
    # This creates a smooth S-curve with gentle acceleration and deceleration
    eased_progress = progress * progress * (3.0 - 2.0 * progress)  # Smoothstep function
    
    yellow = (255, 255, 0)
    blue = (0, 0, 255)
    
    return interpolate_color(eased_progress, 0.0, 1.0, yellow, blue)

def display_color_on_matrix(r, g, b):
    """Display color on middle 4 columns"""
    color = Color(g, r, b)  # Note: rpi_ws281x uses GRB order
    
    # Light up middle 4 columns (columns 2-5)
    for row in range(32):  # All 32 rows
        for col in range(2, 6):  # Columns 2, 3, 4, 5
            led_index = row * 8 + col
            strip.setPixelColor(led_index, color)
    
    strip.show()

def animate_tide_cycle(current_tide_level):
    """Animate smooth cycle: current → blue → yellow → current"""
    if current_tide_level is None:
        return
    
    print("🌊 Animating tide cycle (current → blue → yellow → current)...")
    
    # Get colors for the cycle
    current_color = tide_level_to_color(current_tide_level)
    blue_color = (0, 0, 255)
    yellow_color = (255, 255, 0)
    
    start_time = time.time()
    total_duration = ANIMATION_DURATION
    
    while True:
        elapsed = time.time() - start_time
        progress = elapsed / total_duration
        
        if progress >= 1.0:
            break
        
        # Divide animation into 3 phases: current→blue→yellow→current
        # Each transition gets equal time
        phase_duration = 1.0 / 3.0  # Each phase is 1/3 of total time
        
        if progress < phase_duration:
            # Phase 1: Current color → Blue
            phase_progress = progress / phase_duration
            eased_progress = phase_progress * phase_progress * (3.0 - 2.0 * phase_progress)
            r, g, b = interpolate_color(eased_progress, 0.0, 1.0, current_color, blue_color)
            
        elif progress < 2 * phase_duration:
            # Phase 2: Blue → Yellow
            phase_progress = (progress - phase_duration) / phase_duration
            eased_progress = phase_progress * phase_progress * (3.0 - 2.0 * phase_progress)
            r, g, b = interpolate_color(eased_progress, 0.0, 1.0, blue_color, yellow_color)
            
        else:
            # Phase 3: Yellow → Current color
            phase_progress = (progress - 2 * phase_duration) / phase_duration
            eased_progress = phase_progress * phase_progress * (3.0 - 2.0 * phase_progress)
            r, g, b = interpolate_color(eased_progress, 0.0, 1.0, yellow_color, current_color)
        
        display_color_on_matrix(r, g, b)
        
        # Small delay for very smooth animation (60 FPS)
        time.sleep(1/60)
    
    # Ensure we end exactly on current tide color
    r, g, b = current_color
    display_color_on_matrix(r, g, b)

def display_current_tide(tide_level):
    """Display current tide color for DISPLAY_DURATION seconds"""
    if tide_level is None:
        print("❌ No tide data - showing red error...")
        display_color_on_matrix(255, 0, 0)  # Red error
        time.sleep(DISPLAY_DURATION)
        return
    
    r, g, b = tide_level_to_color(tide_level)
    tide_percent = ((tide_level - LOW_TIDE) / (HIGH_TIDE - LOW_TIDE)) * 100
    tide_percent = max(0, min(100, tide_percent))
    
    # Determine tide description
    if tide_level < LOW_TIDE + 1.0:
        description = "🟡 LOW TIDE"
    elif tide_level > HIGH_TIDE - 1.0:
        description = "🔵 HIGH TIDE"
    else:
        description = "🟢 MID TIDE"
    
    print(f"📍 Current Tide: {tide_level:.2f} ft ({tide_percent:.1f}%) - {description}")
    print(f"   Color: RGB({r}, {g}, {b})")
    
    display_color_on_matrix(r, g, b)
    time.sleep(DISPLAY_DURATION)

def main():
    global strip, current_tide_level, last_tide_update
    
    print("=== Animated Tide LED Display ===")
    print(f"Station: {TIDE_STATION} (San Francisco)")
    print(f"Low tide: {LOW_TIDE} ft -> Yellow")
    print(f"High tide: {HIGH_TIDE} ft -> Blue")
    print(f"Animation: {ANIMATION_DURATION:.0f}s cycle (current→blue→yellow→current) + {DISPLAY_DURATION:.0f}s display")
    print(f"Updates every {UPDATE_INTERVAL} seconds")
    print()
    
    signal.signal(signal.SIGINT, signal_handler)
    
    # Initialize LED strip
    strip = PixelStrip(LED_COUNT, LED_PIN, 800000, 10, False, LED_BRIGHTNESS, 0)
    strip.begin()
    
    try:
        clear_all()
        
        while True:
            current_time = time.time()
            
            # Check if we need to update tide data
            if current_tide_level is None or (current_time - last_tide_update) >= UPDATE_INTERVAL:
                print(f"\n[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] Fetching tide data...")
                
                tide_level, timestamp = get_current_tide()
                if tide_level is not None:
                    current_tide_level = tide_level
                    last_tide_update = current_time
                    print(f"✅ Updated: {tide_level:.2f} ft at {timestamp}")
                else:
                    print("⚠️  Using previous tide data (API unavailable)")
            
            # Phase 1: Animate tide cycle (current → blue → yellow → current)
            animate_tide_cycle(current_tide_level)
            
            # Phase 2: Display current tide color (steady)
            display_current_tide(current_tide_level)
            
    except KeyboardInterrupt:
        print("\nStopping...")
    finally:
        clear_all()
        print("All LEDs cleared")

if __name__ == '__main__':
    main()