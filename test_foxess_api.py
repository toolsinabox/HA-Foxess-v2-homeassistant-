"""Test script for Foxess V2 API using request intercepting."""
import asyncio
import aiohttp
import json

BASE_URL = "https://www.foxesscloud.com"
USERNAME = "eddie@toolsinabox.com.au"
PASSWORD = "Asc221210%"


async def test_login_v2():
    """Test login to Foxess Cloud V2 by trying different endpoints."""
    session = aiohttp.ClientSession()
    
    try:
        # Test 1: Try form-based login
        print("=" * 60)
        print("TEST 1: Form-based login")
        print("=" * 60)
        
        login_endpoints = [
            f"{BASE_URL}/v2/user/login",
            f"{BASE_URL}/v2/login",
            f"{BASE_URL}/c/v0/user/login",
            f"{BASE_URL}/c/user/login",
        ]
        
        for endpoint in login_endpoints:
            print(f"\nTrying endpoint: {endpoint}")
            
            # Try as form data
            form_data = aiohttp.FormData()
            form_data.add_field('user', USERNAME)
            form_data.add_field('password', PASSWORD)
            
            try:
                async with session.post(endpoint, data=form_data) as response:
                    content_type = response.headers.get('Content-Type', '')
                    print(f"  Status: {response.status}")
                    print(f"  Content-Type: {content_type}")
                    
                    if 'json' in content_type:
                        result = await response.json()
                        print(f"  JSON Response: {json.dumps(result, indent=2)}")
                        if result.get("errno") == 0 or "token" in str(result):
                            print("  ✓ SUCCESS!")
                            return result
                    else:
                        text = await response.text()
                        print(f"  Text Response (first 200 chars): {text[:200]}")
            except Exception as e:
                print(f"  ✗ Error: {e}")
        
        # Test 2: Try JSON-based login
        print("\n" + "=" * 60)
        print("TEST 2: JSON-based login")
        print("=" * 60)
        
        json_data = {
            "user": USERNAME,
            "password": PASSWORD,
        }
        
        json_endpoints = [
            f"{BASE_URL}/c/v0/user/login",
            f"{BASE_URL}/c/user/login", 
            f"{BASE_URL}/v2/user/login",
        ]
        
        for endpoint in json_endpoints:
            print(f"\nTrying endpoint: {endpoint}")
            
            headers = {
                "Content-Type": "application/json",
                "Accept": "application/json",
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
            }
            
            try:
                async with session.post(endpoint, json=json_data, headers=headers) as response:
                    content_type = response.headers.get('Content-Type', '')
                    print(f"  Status: {response.status}")
                    print(f"  Content-Type: {content_type}")
                    
                    if 'json' in content_type:
                        result = await response.json()
                        print(f"  JSON Response: {json.dumps(result, indent=2)}")
                        if result.get("errno") == 0 or "token" in str(result):
                            print("  ✓ SUCCESS!")
                            return result
                    else:
                        text = await response.text()
                        print(f"  Text Response (first 200 chars): {text[:200]}")
            except Exception as e:
                print(f"  ✗ Error: {e}")
        
        print("\n" + "=" * 60)
        print("All login attempts failed. Will need to use Selenium.")
        print("=" * 60)
                
    except Exception as err:
        print(f"✗ Major Error: {err}")
    
    finally:
        await session.close()


if __name__ == "__main__":
    asyncio.run(test_login_v2())
