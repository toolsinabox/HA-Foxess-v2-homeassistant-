"""Real login test - inspect actual V2 website behavior."""
import asyncio
import aiohttp
import json

USERNAME = "eddie@toolsinabox.com.au"
PASSWORD = "Asc221210%"


async def inspect_v2_site():
    """Inspect the V2 website to find actual endpoints."""
    
    connector = aiohttp.TCPConnector(ssl=False)
    timeout = aiohttp.ClientTimeout(total=60)
    session = aiohttp.ClientSession(connector=connector, timeout=timeout)
    
    try:
        print("=" * 70)
        print("INSPECTING FOXESS V2 WEBSITE")
        print("=" * 70)
        
        # Step 1: Load the main page and capture cookies
        print("\n[1] Loading main V2 page...")
        async with session.get("https://www.foxesscloud.com/v2/") as response:
            print(f"    Status: {response.status}")
            print(f"    URL: {response.url}")
            cookies = session.cookie_jar.filter_cookies(response.url)
            print(f"    Cookies received: {len(cookies)}")
            for cookie in cookies:
                print(f"      - {cookie.key}: {cookie.value[:20]}...")
            
            html = await response.text()
            print(f"    HTML length: {len(html)}")
            
            # Look for API endpoints in the HTML/JavaScript
            if "api" in html.lower():
                print("    ✓ Found 'api' references in page")
            if "/c/" in html or "/op/" in html:
                print("    ✓ Found endpoint patterns in page")
        
        # Step 2: Try different login endpoints with session cookies
        print("\n[2] Trying login endpoints...")
        
        endpoints_to_try = [
            ("POST", "https://www.foxesscloud.com/c/v0/user/login", "json"),
            ("POST", "https://www.foxesscloud.com/c/v0/user/login", "form"),
            ("POST", "https://www.foxesscloud.com/op/v0/user/login", "json"),
            ("POST", "https://www.foxesscloud.com/generic/v0/login", "json"),
            ("POST", "https://www.foxesscloud.com/login", "json"),
        ]
        
        for method, endpoint, content_type in endpoints_to_try:
            print(f"\n    Trying: {endpoint} ({content_type})")
            
            headers = {
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
                "Accept": "application/json, text/plain, */*",
                "Accept-Language": "en-US,en;q=0.9",
                "Origin": "https://www.foxesscloud.com",
                "Referer": "https://www.foxesscloud.com/v2/",
            }
            
            try:
                if content_type == "json":
                    headers["Content-Type"] = "application/json"
                    data_payload = json.dumps({"user": USERNAME, "password": PASSWORD})
                    
                    async with session.post(endpoint, data=data_payload, headers=headers) as resp:
                        print(f"      Status: {resp.status}")
                        print(f"      Content-Type: {resp.headers.get('Content-Type', 'N/A')}")
                        
                        try:
                            result = await resp.json()
                            print(f"      JSON Response: {json.dumps(result, indent=8)}")
                            
                            # Check for success
                            if resp.status == 200 or result.get("errno") == 0 or "token" in str(result).lower():
                                print("\n      ✓✓✓ SUCCESS! Login worked! ✓✓✓")
                                return session, result
                                
                        except:
                            text = await resp.text()
                            print(f"      Text Response: {text[:200]}")
                
                elif content_type == "form":
                    headers["Content-Type"] = "application/x-www-form-urlencoded"
                    form_data = f"user={USERNAME}&password={PASSWORD}"
                    
                    async with session.post(endpoint, data=form_data, headers=headers) as resp:
                        print(f"      Status: {resp.status}")
                        try:
                            result = await resp.json()
                            print(f"      JSON Response: {json.dumps(result, indent=8)}")
                            
                            if resp.status == 200 or result.get("errno") == 0:
                                print("\n      ✓✓✓ SUCCESS! ✓✓✓")
                                return session, result
                        except:
                            text = await resp.text()
                            print(f"      Text: {text[:200]}")
                            
            except Exception as e:
                print(f"      Error: {e}")
        
        print("\n[3] No standard endpoints worked. V2 likely uses JavaScript for auth.")
        print("     The site probably makes AJAX calls after page load.")
        print("     We need to inspect browser DevTools Network tab.")
        
    except Exception as e:
        print(f"\n✗ Error: {e}")
        import traceback
        traceback.print_exc()
    
    finally:
        await session.close()
    
    return None, None


async def main():
    await inspect_v2_site()
    
    print("\n" + "=" * 70)
    print("NEXT STEPS:")
    print("=" * 70)
    print("Since automated login didn't work, please help me find the real endpoint:")
    print("")
    print("1. Open https://www.foxesscloud.com/v2/ in Chrome/Firefox")
    print("2. Open DevTools (F12) → Network tab")
    print("3. Login with your credentials")
    print("4. Look for the login request (usually a POST to /login or /user/login)")
    print("5. Share:")
    print("   - The full URL")
    print("   - Request Headers")
    print("   - Request Payload (the JSON body)")
    print("   - Response (especially if there's a token)")
    print("")
    print("Then we can update the integration to use the EXACT endpoint!")
    print("=" * 70)


if __name__ == "__main__":
    asyncio.run(main())
