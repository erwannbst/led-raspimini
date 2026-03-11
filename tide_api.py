"""
Client for the tide-data.com REST API.
Fetches tide times, heights and coefficients for French ports.
"""

import logging
from dataclasses import dataclass
from datetime import datetime, date
from typing import Optional

import requests

import config

log = logging.getLogger(__name__)

API_TIMEOUT = 10  # seconds


@dataclass
class TideEvent:
    type: str        # "pleine_mer" (high) or "basse_mer" (low)
    time: str        # "HH:MM" local time
    height_m: float  # meters


@dataclass
class TideDay:
    port: str
    date: str
    coefficient: Optional[int]
    tides: list[TideEvent]

    @property
    def high_tides(self) -> list[TideEvent]:
        return [t for t in self.tides if t.type == "pleine_mer"]

    @property
    def low_tides(self) -> list[TideEvent]:
        return [t for t in self.tides if t.type == "basse_mer"]

    def current_height_estimate(self) -> Optional[float]:
        """Estimate current water height by interpolating between surrounding tide events."""
        now = datetime.now()
        today_str = now.strftime("%Y-%m-%d")

        events: list[tuple[datetime, float]] = []
        for t in self.tides:
            try:
                dt = datetime.strptime(f"{today_str} {t.time}", "%Y-%m-%d %H:%M")
                events.append((dt, t.height_m))
            except ValueError:
                continue

        if len(events) < 2:
            return None

        events.sort(key=lambda e: e[0])

        prev_event = events[0]
        next_event = events[-1]
        for i in range(len(events) - 1):
            if events[i][0] <= now <= events[i + 1][0]:
                prev_event = events[i]
                next_event = events[i + 1]
                break

        span = (next_event[0] - prev_event[0]).total_seconds()
        if span <= 0:
            return prev_event[1]

        elapsed = (now - prev_event[0]).total_seconds()
        progress = max(0.0, min(1.0, elapsed / span))

        # Sinusoidal interpolation for more realistic tidal curve
        import math
        factor = (1 - math.cos(math.pi * progress)) / 2
        return prev_event[1] + (next_event[1] - prev_event[1]) * factor


class TideClient:
    """Thin wrapper around the tide-data.com API."""

    def __init__(self, api_key: str = "", port: str = ""):
        self.api_key = api_key or config.TIDE_API_KEY
        self.port = port or config.TIDE_PORT
        self.base_url = config.TIDE_API_BASE
        self._session = requests.Session()
        self._session.headers["Authorization"] = f"Bearer {self.api_key}"

    def _get(self, path: str, params: dict | None = None) -> dict:
        url = f"{self.base_url}{path}"
        resp = self._session.get(url, params=params, timeout=API_TIMEOUT)
        resp.raise_for_status()
        return resp.json()

    def get_tides(self, day: date | None = None) -> TideDay:
        """Fetch tide data for a given date (defaults to today)."""
        params = {}
        if day:
            params["date"] = day.isoformat()

        data = self._get(f"/tides/{self.port}", params)

        events = [
            TideEvent(
                type=t["type"],
                time=t["time"],
                height_m=t["height_m"],
            )
            for t in data.get("tides", [])
        ]

        return TideDay(
            port=data.get("port", self.port),
            date=data.get("date", (day or date.today()).isoformat()),
            coefficient=data.get("coefficient"),
            tides=events,
        )

    def list_harbors(self) -> list[dict]:
        """Return all available harbors."""
        data = self._get("/harbors")
        return data.get("harbors", [])


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)

    client = TideClient()

    if not client.api_key:
        print("Set TIDE_API_KEY in .env or environment to test the API.")
        print("Listing would require an API key too — skipping live test.")
        raise SystemExit(0)

    print(f"Fetching tides for {client.port}...")
    tide_day = client.get_tides()

    print(f"\nPort: {tide_day.port}")
    print(f"Date: {tide_day.date}")
    print(f"Coefficient: {tide_day.coefficient}")
    print()

    for t in tide_day.tides:
        label = "HIGH" if t.type == "pleine_mer" else "LOW "
        print(f"  {label}  {t.time}  {t.height_m:.2f} m")

    height = tide_day.current_height_estimate()
    if height is not None:
        print(f"\nEstimated current height: {height:.2f} m")
