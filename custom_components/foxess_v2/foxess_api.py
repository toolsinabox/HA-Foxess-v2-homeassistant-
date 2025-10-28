"""Foxess V2 API Client with browser automation fallback."""
import logging
import json
from typing import Dict, Any

from .const import BASE_URL

_LOGGER = logging.getLogger(__name__)

# Try to import browser scraper
try:
    from .foxess_browser import FoxessV2Browser
    BROWSER_AVAILABLE = True
except ImportError:
    BROWSER_AVAILABLE = False


class FoxessV2API:
    """Foxess V2 API Client using browser automation."""

    def __init__(self, username: str, password: str, hass):
        """Initialize the API client."""
        self.username = username
        self.password = password
        self.hass = hass
        self.browser = None
        self.device_sn = None
        
        if not BROWSER_AVAILABLE:
            _LOGGER.warning("Browser scraper not available. Install playwright: pip install playwright && playwright install chromium")

    async def login(self) -> bool:
        """Login to Foxess Cloud V2 using browser automation."""
        try:
            if not BROWSER_AVAILABLE:
                raise Exception("Playwright not installed. Please install: pip install playwright && playwright install chromium")
            
            _LOGGER.info("Logging in to Foxess V2 using browser automation...")
            
            # Create browser instance
            self.browser = FoxessV2Browser(self.username, self.password)
            
            # Start browser and login
            success = await self.browser.login()
            
            if success:
                _LOGGER.info("Successfully logged in to Foxess Cloud V2")
                return True
            else:
                raise Exception("Browser login failed")

        except Exception as err:
            _LOGGER.error(f"Error during login: {err}")
            raise

    async def get_data(self) -> Dict[str, Any]:
        """Get all data from Foxess Cloud using signed requests."""
        try:
            if not self.token:
                await self.login()

            data = {}

            # Get device list first
            path = "/generic/v0/device/list"
            headers = self._get_headers(path)
            
            async with self.session.get(
                f"{BASE_URL}{path}",
                headers=headers,
            ) as response:
                result = await response.json()
                if result.get("errno") == 0:
                    devices = result.get("result", [])
                    if devices:
                        self.device_sn = devices[0].get("deviceSN")
                        _LOGGER.debug(f"Found device: {self.device_sn}")

            if not self.device_sn:
                _LOGGER.error("No devices found")
                return data

            # Get real-time data
            path = "/generic/v0/device/real/query"
            headers = self._get_headers(path)
            
            async with self.session.get(
                f"{BASE_URL}{path}",
                params={"sn": self.device_sn},
                headers=headers,
            ) as response:
                result = await response.json()
                if result.get("errno") == 0:
                    real_data = result.get("result", {})
                    data.update(self._parse_real_data(real_data))

            # Get report data (daily totals)
            path = "/generic/v0/device/report/day"
            headers = self._get_headers(path)
            
            async with self.session.get(
                f"{BASE_URL}{path}",
                params={"sn": self.device_sn},
                headers=headers,
            ) as response:
                result = await response.json()
                if result.get("errno") == 0:
                    report_data = result.get("result", {})
                    data.update(self._parse_report_data(report_data))

            # Get battery data
            path = "/generic/v0/device/battery/info"
            headers = self._get_headers(path)
            
            async with self.session.get(
                f"{BASE_URL}{path}",
                params={"sn": self.device_sn},
                headers=headers,
            ) as response:
                result = await response.json()
                if result.get("errno") == 0:
                    battery_data = result.get("result", {})
                    data.update(self._parse_battery_data(battery_data))

            _LOGGER.debug(f"Retrieved data: {data}")
            return data

        except Exception as err:
            _LOGGER.error(f"Error getting data: {err}")
            # Try to re-login
            self.token = None
            raise

    def _parse_real_data(self, data: Dict) -> Dict[str, Any]:
        """Parse real-time data."""
        parsed = {}
        
        # Map Foxess API fields to our sensor keys
        field_mapping = {
            "pvPower": "pv_power",
            "SoC": "battery_soc",
            "batPower": "battery_power",
            "gridPower": "grid_power",
            "loadPower": "load_power",
            "invPower": "inverter_power",
        }

        for foxess_key, our_key in field_mapping.items():
            if foxess_key in data:
                value = data[foxess_key]
                # Convert to float and handle null values
                try:
                    parsed[our_key] = float(value) if value is not None else 0.0
                except (ValueError, TypeError):
                    parsed[our_key] = 0.0

        return parsed

    def _parse_report_data(self, data: Dict) -> Dict[str, Any]:
        """Parse daily report data."""
        parsed = {}
        
        field_mapping = {
            "generation": "energy_today",
            "generationTotal": "energy_total",
            "feedin": "feed_in_energy_today",
            "gridConsumption": "grid_consumption_today",
            "chargeEnergyToTal": "battery_charge_today",
            "dischargeEnergyToTal": "battery_discharge_today",
        }

        for foxess_key, our_key in field_mapping.items():
            if foxess_key in data:
                value = data[foxess_key]
                try:
                    parsed[our_key] = float(value) if value is not None else 0.0
                except (ValueError, TypeError):
                    parsed[our_key] = 0.0

        return parsed

    def _parse_battery_data(self, data: Dict) -> Dict[str, Any]:
        """Parse battery data."""
        parsed = {}
        
        # Add any additional battery-specific data here
        if "soc" in data:
            try:
                parsed["battery_soc"] = float(data["soc"])
            except (ValueError, TypeError):
                pass

        return parsed

    async def close(self):
        """Close the session."""
        if self.session:
            await self.session.close()
