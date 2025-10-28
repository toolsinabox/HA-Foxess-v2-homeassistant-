"""Foxess V2 API Client with signature authentication."""
import logging
import aiohttp
import json
from typing import Dict, Any
import hashlib
import time

from .const import BASE_URL

_LOGGER = logging.getLogger(__name__)


class FoxessV2API:
    """Foxess V2 API Client with signature-based authentication."""

    def __init__(self, username: str, password: str, hass):
        """Initialize the API client."""
        self.username = username
        self.password = password
        self.hass = hass
        self.session = None
        self.token = None
        self.device_sn = None
        self.lang = "en"

    def _generate_signature(self, path: str, timestamp: str) -> str:
        """Generate MD5 signature for API requests.
        
        Signature format: MD5("{path}\\r\\n{token}\\r\\n{timestamp}")
        """
        text = f"{path}\r\n{self.token}\r\n{timestamp}"
        signature = hashlib.md5(text.encode('utf-8')).hexdigest()
        return signature

    def _get_headers(self, path: str) -> Dict[str, str]:
        """Get request headers with signature."""
        timestamp = str(round(time.time() * 1000))
        signature = self._generate_signature(path, timestamp)
        
        return {
            "token": self.token,
            "lang": self.lang,
            "timestamp": timestamp,
            "signature": signature,
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
            "Content-Type": "application/json",
            "Accept": "application/json",
        }

    async def login(self) -> bool:
        """Login to Foxess Cloud V2.
        
        Note: This attempts multiple login endpoints as Foxess V2 uses a 
        JavaScript-heavy SPA that may require different authentication methods.
        """
        try:
            if self.session is None:
                timeout = aiohttp.ClientTimeout(total=30)
                self.session = aiohttp.ClientSession(timeout=timeout)

            # Try different login endpoints
            login_endpoints = [
                f"{BASE_URL}/c/v0/user/login",  # V0 API endpoint
                f"{BASE_URL}/op/v0/user/login",  # Operations API
            ]
            
            login_data = {
                "user": self.username,
                "password": self.password,
            }

            headers = {
                "Content-Type": "application/json",
                "Accept": "application/json",
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
            }

            # Try each endpoint
            for endpoint in login_endpoints:
                try:
                    _LOGGER.debug(f"Attempting login at: {endpoint}")
                    
                    async with self.session.post(
                        endpoint,
                        json=login_data,
                        headers=headers,
                    ) as response:
                        content_type = response.headers.get('Content-Type', '')
                        
                        if 'json' in content_type:
                            result = await response.json()
                            
                            if result.get("errno") == 0:
                                self.token = result.get("result", {}).get("token")
                                _LOGGER.info("Successfully logged in to Foxess Cloud V2")
                                return True
                            else:
                                _LOGGER.warning(f"Login failed at {endpoint}: {result.get('msg')}")
                        else:
                            _LOGGER.warning(f"Non-JSON response from {endpoint}")
                            
                except Exception as e:
                    _LOGGER.debug(f"Login attempt failed at {endpoint}: {e}")
                    continue
            
            # If all attempts fail
            error_msg = "Unable to login - all endpoints failed. Foxess V2 may use browser-based authentication."
            _LOGGER.error(error_msg)
            raise Exception(error_msg)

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
