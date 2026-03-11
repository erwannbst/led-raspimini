# Tide LED Display

A Raspberry Pi project that visualises live tidal data on a WS2812B LED matrix.  
The colour smoothly transitions from **yellow** (low tide) to **blue** (high tide), refreshed every 15 minutes from the [tide-data.com](https://tide-data.com) API.

![Python 3.9+](https://img.shields.io/badge/python-3.9%2B-blue)

Read the full write-up on my blog: [Surfboard LED — Building a tide display](https://erwann.bestard.fr/projects/surfboard-led)

## Hardware

| Part | Notes |
|---|---|
| Raspberry Pi Zero W (or any Pi) | Runs the display loop |
| WS2812B 8×32 LED matrix | 256 individually addressable LEDs |
| 5 V / 3 A power supply | Enough for full-white at moderate brightness |
| Logic level shifter (optional) | 3.3 V → 5 V on the data line |

Default wiring: data line on **GPIO 18** (PWM0).

## Quick start

```bash
# On the Pi
git clone https://github.com/erwannbst/led-raspimini.git
cd led-raspimini
bash setup.sh

# Configure
cp .env.example .env
# Edit .env → set your TIDE_API_KEY and TIDE_PORT

# Test the LEDs
sudo venv/bin/python simple_led_test.py

# Run the display
sudo venv/bin/python tide_led_display.py
```

## Configuration

All settings live in environment variables (or a `.env` file).  
See [`.env.example`](.env.example) for the full list.

| Variable | Default | Description |
|---|---|---|
| `TIDE_API_KEY` | — | Your tide-data.com API key (required) |
| `TIDE_PORT` | `vannes` | Port identifier (see `/api/v1/harbors`) |
| `LOW_TIDE_M` | `0.5` | Low-tide height for colour mapping (m) |
| `HIGH_TIDE_M` | `5.0` | High-tide height for colour mapping (m) |
| `LED_COUNT` | `256` | Total LEDs on the strip |
| `LED_PIN` | `18` | GPIO pin (must support PWM) |
| `LED_BRIGHTNESS` | `100` | 0–255 |
| `UPDATE_INTERVAL` | `900` | Seconds between API refreshes |

## How it works

1. **Fetch** — `tide_api.py` calls `GET /v1/tides/{port}` and returns today's tide events (times + heights + coefficient).
2. **Interpolate** — Between two known tide events the current water height is estimated with a sinusoidal curve (closer to real tidal harmonics than linear).
3. **Display** — The height is mapped to a yellow→blue gradient displayed on the middle columns of the matrix.  A short looping animation (current → blue → yellow → current) runs between steady displays.

## Project structure

```
├── config.py              # Env-based configuration
├── tide_api.py            # tide-data.com client
├── tide_led_display.py    # Main display loop
├── simple_led_test.py     # Hardware smoke test
├── setup.sh               # Pi first-time setup
├── watch_and_sync.sh      # Dev: auto-rsync on file change
├── requirements.txt
├── .env.example
└── README.md
```

## Development

On your Mac/PC, edit files locally and auto-sync to the Pi:

```bash
# Set target Pi (or edit watch_and_sync.sh defaults)
export PI_USER=pi PI_HOST=raspberrypi.local PI_PATH=/home/pi/tide-led
bash watch_and_sync.sh
```

## API reference

This project uses the [tide-data.com](https://tide-data.com/docs) REST API.  
You need a free API key (30-day trial, 1 000 requests/month).

## License

MIT
