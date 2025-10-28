"""Foxess V2 API Client using web scraping."""
import logging
import aiohttp
from bs4 import BeautifulSoup
import json
from typing import Dict, Any
import asyncio
from datetime import datetime

from .const import BASE_URL

_LOGGER = logging.getLogger(__name__)


class FoxessV2API:
    """Foxess V2 API Client."""

    def __init__(self, username: str, password: str, hass):
        """Initialize the API client."""
        self.username = username
        self.password = password
        self.hass = hass
        self.session = None
        self.token = None
        self.device_sn = None

    async def login(self) -> bool:
        """Login to Foxess Cloud."""
        try:
            if self.session is None:
                self.session = aiohttp.ClientSession()

            # Get the login page first to get any CSRF tokens
            async with self.session.get(f"{BASE_URL}/v2/") as response:
                html = await response.text()
                soup = BeautifulSoup(html, 'html.parser')

            # Prepare login data
            login_data = {
                "user": self.username,
                "password": self.password,
            }

            headers = {
                "Content-Type": "application/json",
                "Accept": "application/json",
            }

            # Attempt login
            async with self.session.post(
                f"{BASE_URL}/op/v0/user/login",
                json=login_data,
                headers=headers,
            ) as response:
                result = await response.json()
                
                if result.get("errno") == 0:
                    self.token = result.get("result", {}).get("token")
                    _LOGGER.info("Successfully logged in to Foxess Cloud")
                    return True
                else:
                    _LOGGER.error("Login failed: %s", result.get("msg"))
                    raise Exception(f"Login failed: {result.get('msg')}")

        except Exception as err:
            _LOGGER.error("Error during login: %s", err)
            raise

    async def get_data(self) -> Dict[str, Any]:
        """Get all data from Foxess Cloud."""
        try:
            if not self.token:
                await self.login()

            headers = {
                "token": self.token,
                "Accept": "application/json",
            }

            data = {}

            # Get device list first
            async with self.session.get(
                f"{BASE_URL}/op/v0/device/list",
                headers=headers,
            ) as response:
                result = await response.json()
                if result.get("errno") == 0:
                    devices = result.get("result", [])
                    if devices:
                        self.device_sn = devices[0].get("deviceSN")
                        _LOGGER.debug("Found device: %s", self.device_sn)

            if not self.device_sn:
                _LOGGER.error("No devices found")
                return data

            # Get real-time data
            async with self.session.get(
                f"{BASE_URL}/op/v0/device/real/query",
                params={"sn": self.device_sn},
                headers=headers,
            ) as response:
                result = await response.json()
                if result.get("errno") == 0:
                    real_data = result.get("result", {})
                    data.update(self._parse_real_data(real_data))

            # Get report data (daily totals)
            async with self.session.get(
                f"{BASE_URL}/op/v0/device/report/day",
                params={"sn": self.device_sn},
                headers=headers,
            ) as response:
                result = await response.json()
                if result.get("errno") == 0:
                    report_data = result.get("result", {})
                    data.update(self._parse_report_data(report_data))

            # Get battery data
            async with self.session.get(
                f"{BASE_URL}/op/v0/device/battery/info",
                params={"sn": self.device_sn},
                headers=headers,
            ) as response:
                result = await response.json()
                if result.get("errno") == 0:
                    battery_data = result.get("result", {})
                    data.update(self._parse_battery_data(battery_data))

            _LOGGER.debug("Retrieved data: %s", data)
            return data

        except Exception as err:
            _LOGGER.error("Error getting data: %s", err)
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
