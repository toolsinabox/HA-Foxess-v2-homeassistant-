"""Try to get session token then login."""
import asyncio
import aiohttp
import json
import hashlib
import time

USERNAME = "eddie@toolsinabox.com.au"
PASSWORD = "Asc221210%"


async def try_full_flow():
    """Try complete login flow with proper session."""
    
    connector = aiohttp.TCPConnector(ssl=False)
    timeout = aiohttp.ClientTimeout(total=60)
    session = aiohttp.ClientSession(connector=connector, timeout=timeout)
    
    try:
        print("=" * 70)
        print("ATTEMPTING FULL LOGIN FLOW")
        print("=" * 70)
        
        # Step 1: Get the page to establish session
        print("\n[1] Getting V2 page to establish session...")
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
            "Accept-Language": "en-US,en;q=0.9",
        }
        
        async with session.get("https://www.foxesscloud.com/v2/", headers=headers) as response:
            print(f"    Status: {response.status}")
            html = await response.text()
            
            # Check for any tokens in the HTML
            if "token" in html.lower():
                print("    ✓ Found token reference in HTML")
            
            # Get all cookies
            cookies = session.cookie_jar.filter_cookies(response.url)
            print(f"    Cookies: {len(cookies)}")
            for cookie in cookies:
                print(f"      - {cookie.key} = {cookie.value}")
        
        await asyncio.sleep(1)
        
        # Step 2: Try login with generic endpoint
        print("\n[2] Attempting login at /generic/v0/login...")
        
        login_headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
            "Accept": "application/json, text/plain, */*",
            "Accept-Language": "en-US,en;q=0.9",
            "Content-Type": "application/json",
            "Origin": "https://www.foxesscloud.com",
            "Referer": "https://www.foxesscloud.com/v2/",
            "Sec-Fetch-Dest": "empty",
            "Sec-Fetch-Mode": "cors",
            "Sec-Fetch-Site": "same-origin",
        }
        
        login_data = {
            "user": USERNAME,
            "password": PASSWORD,
        }
        
        async with session.post(
            "https://www.foxesscloud.com/generic/v0/login",
            json=login_data,
            headers=login_headers
        ) as response:
            print(f"    Status: {response.status}")
            print(f"    Content-Type: {response.headers.get('Content-Type')}")
            
            result = await response.json()
            print(f"    Response: {json.dumps(result, indent=4)}")
            
            if result.get("errno") == 0:
                print("\n    ✓✓✓ LOGIN SUCCESS! ✓✓✓")
                token = result.get("result", {}).get("token")
                print(f"    Token: {token}")
                
                # Step 3: Try to get device list
                print("\n[3] Getting device list...")
                device_headers = {
                    **login_headers,
                    "token": token,
                }
                
                async with session.get(
                    "https://www.foxesscloud.com/generic/v0/device/list",
                    headers=device_headers
                ) as resp:
                    print(f"    Status: {resp.status}")
                    dev_result = await resp.json()
                    print(f"    Response: {json.dumps(dev_result, indent=4)}")
                    
                return True, token, dev_result
            else:
                print(f"\n    ✗ Login failed: {result.get('msg')}")
                print(f"    Error code: {result.get('errno')}")
                
                # errno 40256 means we need something else first
                if result.get("errno") == 40256:
                    print("\n    This error suggests we need a session token or signature first.")
                    print("    The V2 site might use additional security like:")
                    print("    - CSRF tokens")
                    print("    - Signatures/HMAC")
                    print("    - Captcha")
                    print("    - Time-based tokens")
                
        return False, None, None
        
    except Exception as e:
        print(f"\n✗ Error: {e}")
        import traceback
        traceback.print_exc()
        return False, None, None
    
    finally:
        await session.close()


async def main():
    success, token, devices = await try_full_flow()
    
    print("\n" + "=" * 70)
    print("RESULT:")
    print("=" * 70)
    
    if success:
        print("✓ Successfully logged in!")
        print(f"✓ Token obtained: {token[:20]}...")
        print(f"✓ Found {len(devices.get('result', []))} devices")
    else:
        print("✗ Login failed with automated method")
        print("\nPLEASE HELP:")
        print("1. Go to: https://www.foxesscloud.com/v2/")
        print("2. Open DevTools (F12) → Network tab")
        print("3. Clear the network log")
        print("4. Enter your username and password")
        print("5. Click Login")
        print("6. Find the login request in Network tab")
        print("7. Share:")
        print("   - Request URL")
        print("   - Request Headers (especially any tokens, signatures)")
        print("   - Request Payload")
        print("   - Response")
        print("\nThis will show me EXACTLY what the V2 site expects!")
    
    print("=" * 70)


if __name__ == "__main__":
    asyncio.run(main())
