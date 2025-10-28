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
        """Get all data from Foxess Cloud using browser scraping."""
        try:
            if not self.browser:
                await self.login()

            _LOGGER.debug("Getting data from Foxess V2...")
            
            # Get data from browser
            data = await self.browser.get_data()
            
            _LOGGER.debug(f"Retrieved data: {data}")
            return data

        except Exception as err:
            _LOGGER.error(f"Error getting data: {err}")
            raise

    async def close(self):
        """Close the browser session."""
        if self.browser:
            await self.browser.close()
