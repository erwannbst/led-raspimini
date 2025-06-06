#!/usr/bin/env python3
"""
Test script to verify NOAA tide API without LED hardware
"""

import requests
import xml.etree.ElementTree as ET
from datetime import datetime

# Tide configuration
TIDE_STATION = "9414290"  # San Francisco
TIDE_API_URL = "https://api.tidesandcurrents.noaa.gov/api/prod/datagetter"

# Tide level ranges (in feet above MLLW)
LOW_TIDE = 1.2
HIGH_TIDE = 5.9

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
            
    except Exception as e:
        print(f"Error: {e}")
        return None, None

def tide_level_to_color(tide_level):
    """Convert tide level to RGB color"""
    if tide_level <= LOW_TIDE:
        return (255, 255, 0)  # Yellow
    elif tide_level >= HIGH_TIDE:
        return (0, 0, 255)    # Blue
    
    # Interpolate between yellow and blue
    factor = (tide_level - LOW_TIDE) / (HIGH_TIDE - LOW_TIDE)
    
    r = int(255 * (1 - factor))  # Red decreases
    g = int(255 * (1 - factor))  # Green decreases  
    b = int(255 * factor)        # Blue increases
    
    return (r, g, b)

def main():
    print("=== NOAA Tide API Test ===")
    print(f"Station: {TIDE_STATION} (San Francisco)")
    print(f"Low tide: {LOW_TIDE} ft -> Yellow (255,255,0)")
    print(f"High tide: {HIGH_TIDE} ft -> Blue (0,0,255)")
    print()
    
    print("Fetching current tide data...")
    tide_level, timestamp = get_current_tide()
    
    if tide_level is not None:
        # Calculate color and percentage
        tide_percent = ((tide_level - LOW_TIDE) / (HIGH_TIDE - LOW_TIDE)) * 100
        tide_percent = max(0, min(100, tide_percent))  # Clamp to 0-100%
        
        r, g, b = tide_level_to_color(tide_level)
        
        print(f"✅ SUCCESS!")
        print(f"Tide Level: {tide_level:.2f} ft ({tide_percent:.1f}%)")
        print(f"Color: RGB({r}, {g}, {b})")
        print(f"Timestamp: {timestamp}")
        
        # Determine tide description
        if tide_level < LOW_TIDE + 1.0:
            description = "🟡 LOW TIDE"
        elif tide_level > HIGH_TIDE - 1.0:
            description = "🔵 HIGH TIDE"
        else:
            description = "🟢 MID TIDE"
        
        print(f"Status: {description}")
        
    else:
        print("❌ Failed to get tide data")

if __name__ == '__main__':
    main() 