#!/usr/bin/env python3
"""
Quick hardware test — lights up the active LED columns in yellow,
then blue, to verify wiring and matrix orientation.
"""

import signal
import sys
import time

from rpi_ws281x import Color, PixelStrip

import config

strip: PixelStrip | None = None


def _shutdown(_sig, _frame):
    if strip:
        for i in range(config.LED_COUNT):
            strip.setPixelColor(i, Color(0, 0, 0))
        strip.show()
    sys.exit(0)


def fill_columns(color: Color):
    for row in range(config.LED_ROWS):
        for col in range(config.LED_COL_START, config.LED_COL_END + 1):
            strip.setPixelColor(row * config.LED_COLS + col, color)
    strip.show()


def main():
    global strip
    print("=== LED Matrix Test ===")
    print(f"Matrix : {config.LED_COLS}x{config.LED_ROWS} ({config.LED_COUNT} LEDs)")
    print(f"Columns: {config.LED_COL_START}–{config.LED_COL_END}")
    print()

    signal.signal(signal.SIGINT, _shutdown)
    signal.signal(signal.SIGTERM, _shutdown)

    strip = PixelStrip(
        config.LED_COUNT,
        config.LED_PIN,
        800000,
        10,
        False,
        config.LED_BRIGHTNESS,
        0,
    )
    strip.begin()

    yellow = Color(255, 255, 0)
    blue = Color(0, 0, 255)

    try:
        while True:
            print("Yellow…")
            fill_columns(yellow)
            time.sleep(3)

            print("Blue…")
            fill_columns(blue)
            time.sleep(3)
    finally:
        _shutdown(None, None)


if __name__ == "__main__":
    main()
