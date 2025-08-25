# tle_manager.py
import requests
import datetime as dt
from skyfield.api import Loader, EarthSatellite

# Local Skyfield loader for caching
load = Loader('./data')   # will create a ./data folder for caching ephemeris files
ts = load.timescale()

TLE_URL = "https://celestrak.org/NORAD/elements/gp.php?GROUP=active&FORMAT=tle"

class TLEManager:
    def __init__(self):
        self.satellites = {}
        self.last_refresh = None

    def refresh(self):
        """Download fresh TLEs from Celestrak once per day."""
        now = dt.datetime.now().date()
        print(f"Last refresh: {self.last_refresh}, Now: {now}")
        if self.last_refresh == now:
            print("cached TLEs are fresh.")
            return  # already fresh today

        print("Fetching new TLEs from Celestrak...")
        resp = requests.get(TLE_URL)
        resp.raise_for_status()
        tle_text = resp.text.strip().splitlines()

        sats = {}
        for i in range(0, len(tle_text), 3):
            name = tle_text[i].strip()
            line1 = tle_text[i+1].strip()
            line2 = tle_text[i+2].strip()
            sat = EarthSatellite(line1, line2, name, ts)
            norad = int(line2[2:7])  # NORAD catalog number
            sats[norad] = sat

        self.satellites = sats
        self.last_refresh = now
        print(f"Loaded {len(sats)} satellites.")

    def get_satellites(self):
        self.refresh()
        return self.satellites

# singleton instance
tle_manager = TLEManager()
tle_manager.refresh()
tle_manager.refresh()
