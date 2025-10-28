"""Test browser scraper with real credentials."""
import asyncio
from playwright.async_api import async_playwright
import json

USERNAME = "eddie@toolsinabox.com.au"
PASSWORD = "Asc221210%"


async def get_foxess_data():
    """Get real data from Foxess V2."""
    
    playwright = await async_playwright().start()
    
    try:
        print("🌐 Starting browser...")
        browser = await playwright.chromium.launch(
            headless=True,
            args=['--no-sandbox', '--disable-dev-shm-usage', '--disable-gpu']
        )
        
        context = await browser.new_context(
            viewport={'width': 1920, 'height': 1080},
            user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        )
        
        page = await context.new_page()
        
        print("🔐 Logging in to Foxess V2...")
        await page.goto('https://www.foxesscloud.com/v2/', wait_until='networkidle', timeout=60000)
        
        await asyncio.sleep(3)
        
        # Enter credentials
        print("   ✏️ Entering username...")
        await page.fill('input[type="text"], input[type="email"]', USERNAME)
        
        print("   ✏️ Entering password...")
        await page.fill('input[type="password"]', PASSWORD)
        
        await asyncio.sleep(1)
        
        # Click login
        print("   🖱️ Clicking login...")
        await page.click('button:has-text("Log In"), button:has-text("Login"), button[type="submit"]')
        
        await asyncio.sleep(8)
        
        current_url = page.url
        print(f"   📍 Current URL: {current_url}")
        
        if 'login' in current_url.lower():
            print("   ❌ Still on login page - login failed")
            await page.screenshot(path='/app/login_failed.png')
            print("   📸 Screenshot saved to /app/login_failed.png")
            return None
        
        print("   ✅ Login successful!")
        
        # Wait for dashboard to load
        print("\n📊 Loading dashboard data...")
        await asyncio.sleep(5)
        
        # Take screenshot
        await page.screenshot(path='/app/dashboard.png')
        print("   📸 Dashboard screenshot saved")
        
        # Extract data using JavaScript
        print("\n🔍 Extracting inverter data...")
        data = await page.evaluate("""
            () => {
                const result = {
                    url: window.location.href,
                    title: document.title
                };
                
                // Try to find Vue app data
                const app = document.querySelector('#app').__vue__;
                if (app && app.$store) {
                    result.store = JSON.parse(JSON.stringify(app.$store.state));
                }
                
                // Extract visible text data
                const extractText = (selector) => {
                    const el = document.querySelector(selector);
                    return el ? el.textContent.trim() : null;
                };
                
                // Look for common data patterns
                result.text_data = {};
                document.querySelectorAll('[class*="value"], [class*="data"], [class*="power"]').forEach((el, i) => {
                    const text = el.textContent.trim();
                    if (text && text.length < 50) {
                        result.text_data[`element_${i}`] = text;
                    }
                });
                
                return result;
            }
        """)
        
        print("\n" + "="*60)
        print("📊 YOUR FOXESS INVERTER DATA")
        print("="*60)
        print(json.dumps(data, indent=2))
        print("="*60)
        
        await browser.close()
        await playwright.stop()
        
        return data
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        
        try:
            await page.screenshot(path='/app/error_screenshot.png')
            print("📸 Error screenshot saved")
        except:
            pass
        
        await browser.close()
        await playwright.stop()
        return None


if __name__ == "__main__":
    asyncio.run(get_foxess_data())
