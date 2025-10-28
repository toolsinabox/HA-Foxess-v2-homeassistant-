"""Test the updated Foxess V2 API with signature authentication."""
import asyncio
import aiohttp
import hashlib
import time
import json

BASE_URL = "https://www.foxesscloud.com"
USERNAME = "eddie@toolsinabox.com.au"
PASSWORD = "Asc221210%"


def generate_signature(path: str, token: str, timestamp: str) -> str:
    """Generate MD5 signature."""
    text = f"{path}\r\n{token}\r\n{timestamp}"
    return hashlib.md5(text.encode('utf-8')).hexdigest()


async def test_api():
    """Test the Foxess V2 API."""
    print("=" * 70)
    print("TESTING FOXESS V2 API WITH SIGNATURE AUTHENTICATION")
    print("=" * 70)
    
    session = aiohttp.ClientSession()
    token = None
    
    try:
        # Step 1: Login
        print("\n[1] Logging in...")
        
        login_data = {"user": USERNAME, "password": PASSWORD}
        headers = {
            "Content-Type": "application/json",
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)",
        }
        
        async with session.post(
            f"{BASE_URL}/generic/v0/login",
            json=login_data,
            headers=headers
        ) as response:
            result = await response.json()
            print(f"    Status: {response.status}")
            print(f"    Response: {json.dumps(result, indent=4)}")
            
            if result.get("errno") == 0:
                token = result.get("result", {}).get("token")
                print(f"\n    ✓ Login successful!")
                print(f"    ✓ Token: {token[:30]}...")
            else:
                print(f"\n    ✗ Login failed: {result.get('msg')}")
                return
        
        # Step 2: Get device list
        print("\n[2] Getting device list...")
        
        path = "/generic/v0/device/list"
        timestamp = str(round(time.time() * 1000))
        signature = generate_signature(path, token, timestamp)
        
        headers = {
            "token": token,
            "lang": "en",
            "timestamp": timestamp,
            "signature": signature,
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)",
        }
        
        async with session.get(f"{BASE_URL}{path}", headers=headers) as response:
            result = await response.json()
            print(f"    Status: {response.status}")
            print(f"    Response: {json.dumps(result, indent=4)}")
            
            if result.get("errno") == 0:
                devices = result.get("result", [])
                if devices:
                    device_sn = devices[0].get("deviceSN")
                    print(f"\n    ✓ Found {len(devices)} device(s)")
                    print(f"    ✓ Device SN: {device_sn}")
                    
                    # Step 3: Get real-time data
                    print("\n[3] Getting real-time data...")
                    
                    path = "/generic/v0/device/real/query"
                    timestamp = str(round(time.time() * 1000))
                    signature = generate_signature(path, token, timestamp)
                    
                    headers["timestamp"] = timestamp
                    headers["signature"] = signature
                    
                    async with session.get(
                        f"{BASE_URL}{path}",
                        params={"sn": device_sn},
                        headers=headers
                    ) as response:
                        result = await response.json()
                        print(f"    Status: {response.status}")
                        print(f"    Data: {json.dumps(result, indent=4)}")
                        
                        if result.get("errno") == 0:
                            print("\n" + "=" * 70)
                            print("✓✓✓ SUCCESS! THE INTEGRATION IS WORKING! ✓✓✓")
                            print("=" * 70)
                        else:
                            print(f"\n    Note: {result.get('msg')}")
                else:
                    print("    No devices found")
            else:
                print(f"    Error: {result.get('msg')}")
                
    except Exception as e:
        print(f"\n✗ Error: {e}")
        import traceback
        traceback.print_exc()
    
    finally:
        await session.close()


if __name__ == "__main__":
    asyncio.run(test_api())

