"""
Configuration for the Tide LED Display.
Override defaults via environment variables or a .env file.
"""

import os

def _load_dotenv():
    env_path = os.path.join(os.path.dirname(__file__), ".env")
    if not os.path.exists(env_path):
        return
    with open(env_path) as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, _, value = line.partition("=")
            os.environ.setdefault(key.strip(), value.strip())

_load_dotenv()

# --- Tide-data.com API ---------------------------------------------------
TIDE_API_KEY = os.environ.get("TIDE_API_KEY", "")
TIDE_API_BASE = "https://www.tide-data.com/api/v1"
TIDE_PORT = os.environ.get("TIDE_PORT", "vannes")

# --- Tide level thresholds (meters, typical for Gulf of Morbihan) ---------
LOW_TIDE_M = float(os.environ.get("LOW_TIDE_M", "0.5"))
HIGH_TIDE_M = float(os.environ.get("HIGH_TIDE_M", "5.0"))

# --- LED hardware ---------------------------------------------------------
LED_COUNT = int(os.environ.get("LED_COUNT", "256"))       # 8x32 matrix
LED_PIN = int(os.environ.get("LED_PIN", "18"))             # GPIO pin
LED_BRIGHTNESS = int(os.environ.get("LED_BRIGHTNESS", "100"))
LED_COLS = int(os.environ.get("LED_COLS", "8"))
LED_ROWS = int(os.environ.get("LED_ROWS", "32"))

# Display columns (middle strip of the matrix)
LED_COL_START = int(os.environ.get("LED_COL_START", "2"))
LED_COL_END = int(os.environ.get("LED_COL_END", "5"))     # inclusive

# --- Timing ---------------------------------------------------------------
ANIMATION_DURATION = float(os.environ.get("ANIMATION_DURATION", "2.0"))
DISPLAY_DURATION = float(os.environ.get("DISPLAY_DURATION", "10.0"))
UPDATE_INTERVAL = int(os.environ.get("UPDATE_INTERVAL", "86400"))  # 24 h
