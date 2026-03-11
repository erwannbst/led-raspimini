#!/usr/bin/env python3
"""
Tide LED Display — main entry point.

Fetches tidal data from tide-data.com and drives a WS2812B LED matrix:
  1. Smooth colour animation (yellow ↔ blue) representing the tidal range.
  2. Steady display of the current tide colour.
  3. Repeats, refreshing data every UPDATE_INTERVAL seconds.

Yellow = low tide, Blue = high tide.
"""

import logging
import math
import signal
import sys
import time
from datetime import datetime

import config
from tide_api import TideClient, TideDay

log = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Lazy LED import — allows running on non-Pi machines for testing
# ---------------------------------------------------------------------------
_strip = None
_Color = None


def _init_strip():
    global _strip, _Color
    if _strip is not None:
        return

    from rpi_ws281x import Color, PixelStrip

    _Color = Color
    _strip = PixelStrip(
        config.LED_COUNT,
        config.LED_PIN,
        800000,
        10,
        False,
        config.LED_BRIGHTNESS,
        0,
    )
    _strip.begin()


# ---------------------------------------------------------------------------
# Low-level LED helpers
# ---------------------------------------------------------------------------

def clear_all():
    if _strip is None:
        return
    for i in range(config.LED_COUNT):
        _strip.setPixelColor(i, _Color(0, 0, 0))
    _strip.show()


def set_matrix_color(r: int, g: int, b: int):
    """Fill the active columns with a single colour."""
    color = _Color(g, r, b)  # GRB ordering
    for row in range(config.LED_ROWS):
        for col in range(config.LED_COL_START, config.LED_COL_END + 1):
            _strip.setPixelColor(row * config.LED_COLS + col, color)
    _strip.show()


# ---------------------------------------------------------------------------
# Colour math
# ---------------------------------------------------------------------------

def lerp_color(c1: tuple, c2: tuple, t: float) -> tuple[int, int, int]:
    """Linearly interpolate between two RGB tuples, t in [0, 1]."""
    t = max(0.0, min(1.0, t))
    return (
        int(c1[0] + (c2[0] - c1[0]) * t),
        int(c1[1] + (c2[1] - c1[1]) * t),
        int(c1[2] + (c2[2] - c1[2]) * t),
    )


def smoothstep(t: float) -> float:
    t = max(0.0, min(1.0, t))
    return t * t * (3.0 - 2.0 * t)


YELLOW = (255, 255, 0)
BLUE = (0, 0, 255)
RED = (255, 0, 0)


def height_to_color(height_m: float) -> tuple[int, int, int]:
    factor = (height_m - config.LOW_TIDE_M) / (config.HIGH_TIDE_M - config.LOW_TIDE_M)
    factor = max(0.0, min(1.0, factor))
    return lerp_color(YELLOW, BLUE, factor)


# ---------------------------------------------------------------------------
# Animations
# ---------------------------------------------------------------------------

def animate_tide_cycle(current_color: tuple):
    """Three-phase animation: current → blue → yellow → current."""
    phases = [
        (current_color, BLUE),
        (BLUE, YELLOW),
        (YELLOW, current_color),
    ]
    start = time.time()
    duration = config.ANIMATION_DURATION

    while True:
        elapsed = time.time() - start
        progress = elapsed / duration
        if progress >= 1.0:
            break

        phase_idx = min(int(progress * 3), 2)
        local_t = smoothstep((progress * 3) - phase_idx)
        c1, c2 = phases[phase_idx]
        r, g, b = lerp_color(c1, c2, local_t)
        set_matrix_color(r, g, b)
        time.sleep(1 / 60)

    set_matrix_color(*current_color)


def display_steady(color: tuple, label: str):
    """Show a steady colour for DISPLAY_DURATION seconds."""
    r, g, b = color
    log.info("%s — RGB(%d, %d, %d)", label, r, g, b)
    set_matrix_color(r, g, b)
    time.sleep(config.DISPLAY_DURATION)


# ---------------------------------------------------------------------------
# Main loop
# ---------------------------------------------------------------------------

def _signal_handler(_sig, _frame):
    log.info("Shutting down…")
    clear_all()
    sys.exit(0)


def _tide_label(height_m: float) -> str:
    low = config.LOW_TIDE_M
    high = config.HIGH_TIDE_M
    pct = (height_m - low) / (high - low) * 100
    pct = max(0, min(100, pct))

    third = (high - low) / 3
    if height_m < low + third:
        tag = "LOW"
    elif height_m > high - third:
        tag = "HIGH"
    else:
        tag = "MID"

    return f"{tag} tide — {height_m:.2f} m ({pct:.0f}%)"


def main():
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s  %(levelname)-7s  %(message)s",
        datefmt="%H:%M:%S",
    )

    if not config.TIDE_API_KEY:
        log.error(
            "TIDE_API_KEY is not set. "
            "Create a .env file with TIDE_API_KEY=mk_your_key"
        )
        sys.exit(1)

    log.info("=== Tide LED Display ===")
    log.info("Port      : %s", config.TIDE_PORT)
    log.info("LED matrix: %dx%d (%d LEDs)", config.LED_COLS, config.LED_ROWS, config.LED_COUNT)
    log.info("Tide range: %.1f m – %.1f m", config.LOW_TIDE_M, config.HIGH_TIDE_M)
    log.info("Refresh   : every %d s", config.UPDATE_INTERVAL)

    signal.signal(signal.SIGINT, _signal_handler)
    signal.signal(signal.SIGTERM, _signal_handler)

    _init_strip()

    client = TideClient()
    tide_day: TideDay | None = None
    last_fetch = 0.0

    try:
        clear_all()

        while True:
            now = time.time()

            if tide_day is None or (now - last_fetch) >= config.UPDATE_INTERVAL:
                log.info("Fetching tide data…")
                try:
                    tide_day = client.get_tides()
                    last_fetch = now
                    coeff = tide_day.coefficient or "n/a"
                    log.info(
                        "Updated — %s, coeff %s, %d events",
                        tide_day.port,
                        coeff,
                        len(tide_day.tides),
                    )
                    for t in tide_day.tides:
                        kind = "HIGH" if t.type == "pleine_mer" else "LOW "
                        log.info("  %s  %s  %.2f m", kind, t.time, t.height_m)
                except Exception:
                    log.exception("Failed to fetch tide data")
                    if tide_day is None:
                        log.warning("No cached data — showing error colour")
                        set_matrix_color(*RED)
                        time.sleep(config.DISPLAY_DURATION)
                        continue

            height = tide_day.current_height_estimate()
            if height is None:
                log.warning("Cannot estimate height — not enough tide events")
                set_matrix_color(*RED)
                time.sleep(config.DISPLAY_DURATION)
                continue

            color = height_to_color(height)
            label = _tide_label(height)

            animate_tide_cycle(color)
            display_steady(color, label)

    except KeyboardInterrupt:
        log.info("Interrupted")
    finally:
        clear_all()
        log.info("LEDs cleared — bye")


if __name__ == "__main__":
    main()
