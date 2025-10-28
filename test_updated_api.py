"""Test the updated Foxess V2 API with signature authentication."""
import asyncio
import sys
sys.path.insert(0, '/app/custom_components/foxess_v2')

from foxess_api import FoxessV2API

USERNAME = "eddie@toolsinabox.com.au"
PASSWORD = "Asc221210%"


async def test_api():
    """Test the Foxess V2 API."""
    print("=" * 70)
    print("TESTING FOXESS V2 API WITH SIGNATURE AUTHENTICATION")
    print("=" * 70)
    
    # Create API client
    api = FoxessV2API(USERNAME, PASSWORD, None)
    
    try:
        # Step 1: Login
        print("\n[1] Logging in...")
        success = await api.login()
        
        if success:
            print(f"    ✓ Login successful!")
            print(f"    ✓ Token: {api.token[:20]}...")
            
            # Step 2: Get data
            print("\n[2] Fetching device data...")
            data = await api.get_data()
            
            print(f"\n[3] Retrieved {len(data)} data points:")
            for key, value in data.items():
                print(f"    {key}: {value}")
            
            print("\n" + "=" * 70)
            print("SUCCESS! Integration is working!")
            print("=" * 70)
            
        else:
            print("    ✗ Login failed")
            
    except Exception as e:
        print(f"\n✗ Error: {e}")
        import traceback
        traceback.print_exc()
    
    finally:
        if api.session:
            await api.close()


if __name__ == "__main__":
    asyncio.run(test_api())
