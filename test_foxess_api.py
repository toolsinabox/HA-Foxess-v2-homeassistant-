"""Test script for Foxess V2 API."""
import asyncio
import aiohttp
import json
from bs4 import BeautifulSoup

BASE_URL = "https://www.foxesscloud.com"
USERNAME = "eddie@toolsinabox.com.au"
PASSWORD = "Asc221210%"


async def test_login():
    """Test login to Foxess Cloud."""
    session = aiohttp.ClientSession()
    
    try:
        # Get the main page first
        print("1. Getting main page...")
        async with session.get(f"{BASE_URL}/v2/") as response:
            html = await response.text()
            print(f"   Status: {response.status}")
            print(f"   Content length: {len(html)}")
        
        # Try login
        print("\n2. Attempting login...")
        login_data = {
            "user": USERNAME,
            "password": PASSWORD,
        }
        
        headers = {
            "Content-Type": "application/json",
            "Accept": "application/json",
        }
        
        async with session.post(
            f"{BASE_URL}/op/v0/user/login",
            json=login_data,
            headers=headers,
        ) as response:
            result = await response.json()
            print(f"   Status: {response.status}")
            print(f"   Response: {json.dumps(result, indent=2)}")
            
            if result.get("errno") == 0:
                token = result.get("result", {}).get("token")
                print(f"   ✓ Login successful! Token: {token[:20]}...")
                
                # Get device list
                print("\n3. Getting device list...")
                headers["token"] = token
                
                async with session.get(
                    f"{BASE_URL}/op/v0/device/list",
                    headers=headers,
                ) as response:
                    result = await response.json()
                    print(f"   Status: {response.status}")
                    print(f"   Response: {json.dumps(result, indent=2)}")
                    
                    if result.get("errno") == 0:
                        devices = result.get("result", [])
                        if devices:
                            device_sn = devices[0].get("deviceSN")
                            print(f"   ✓ Found device: {device_sn}")
                            
                            # Get real-time data
                            print("\n4. Getting real-time data...")
                            async with session.get(
                                f"{BASE_URL}/op/v0/device/real/query",
                                params={"sn": device_sn},
                                headers=headers,
                            ) as response:
                                result = await response.json()
                                print(f"   Status: {response.status}")
                                print(f"   Response: {json.dumps(result, indent=2)}")
                            
                            # Get daily report
                            print("\n5. Getting daily report...")
                            async with session.get(
                                f"{BASE_URL}/op/v0/device/report/day",
                                params={"sn": device_sn},
                                headers=headers,
                            ) as response:
                                result = await response.json()
                                print(f"   Status: {response.status}")
                                print(f"   Response: {json.dumps(result, indent=2)}")
                        else:
                            print("   ✗ No devices found")
            else:
                print(f"   ✗ Login failed: {result.get('msg')}")
                
    except Exception as err:
        print(f"   ✗ Error: {err}")
    
    finally:
        await session.close()


if __name__ == "__main__":
    asyncio.run(test_login())
