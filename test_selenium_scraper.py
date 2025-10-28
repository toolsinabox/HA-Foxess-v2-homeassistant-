"""Test Selenium scraper for Foxess V2."""
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
import time
import json

USERNAME = "eddie@toolsinabox.com.au"
PASSWORD = "Asc221210%"


def test_selenium_login():
    """Test login using Selenium."""
    
    # Setup Chrome options
    chrome_options = Options()
    chrome_options.add_argument('--headless')
    chrome_options.add_argument('--no-sandbox')
    chrome_options.add_argument('--disable-dev-shm-usage')
    chrome_options.add_argument('--disable-gpu')
    
    driver = None
    
    try:
        print("Initializing Chrome driver...")
        driver = webdriver.Chrome(options=chrome_options)
        driver.set_page_load_timeout(30)
        
        print("\n1. Loading Foxess V2 login page...")
        driver.get("https://www.foxesscloud.com/v2/")
        time.sleep(3)
        
        print(f"   Page title: {driver.title}")
        print(f"   Current URL: {driver.current_url}")
        
        # Save screenshot
        driver.save_screenshot("/app/foxess_01_login_page.png")
        print("   Screenshot saved: foxess_01_login_page.png")
        
        # Try to find username field
        print("\n2. Looking for login form...")
        possible_user_selectors = [
            (By.NAME, "user"),
            (By.NAME, "username"),
            (By.NAME, "email"),
            (By.ID, "user"),
            (By.ID, "username"),
            (By.ID, "email"),
            (By.CSS_SELECTOR, "input[type='text']"),
            (By.CSS_SELECTOR, "input[type='email']"),
            (By.XPATH, "//input[@placeholder='Email']"),
            (By.XPATH, "//input[@placeholder='Username']"),
        ]
        
        username_field = None
        for by_type, selector in possible_user_selectors:
            try:
                username_field = WebDriverWait(driver, 5).until(
                    EC.presence_of_element_located((by_type, selector))
                )
                print(f"   ✓ Found username field: {by_type} = {selector}")
                break
            except:
                pass
        
        if not username_field:
            print("   ✗ Could not find username field")
            print("\n   Available input fields:")
            inputs = driver.find_elements(By.TAG_NAME, "input")
            for i, inp in enumerate(inputs):
                print(f"      Input {i}: type={inp.get_attribute('type')}, name={inp.get_attribute('name')}, id={inp.get_attribute('id')}")
            return
        
        # Try to find password field
        possible_pass_selectors = [
            (By.NAME, "password"),
            (By.ID, "password"),
            (By.CSS_SELECTOR, "input[type='password']"),
        ]
        
        password_field = None
        for by_type, selector in possible_pass_selectors:
            try:
                password_field = driver.find_element(by_type, selector)
                print(f"   ✓ Found password field: {by_type} = {selector}")
                break
            except:
                pass
        
        if not password_field:
            print("   ✗ Could not find password field")
            return
        
        # Enter credentials
        print("\n3. Entering credentials...")
        username_field.clear()
        username_field.send_keys(USERNAME)
        print("   ✓ Username entered")
        
        password_field.clear()
        password_field.send_keys(PASSWORD)
        print("   ✓ Password entered")
        
        time.sleep(1)
        driver.save_screenshot("/app/foxess_02_credentials_entered.png")
        print("   Screenshot saved: foxess_02_credentials_entered.png")
        
        # Find and click login button
        print("\n4. Looking for login button...")
        possible_button_selectors = [
            (By.XPATH, "//button[contains(text(), 'Log In')]"),
            (By.XPATH, "//button[contains(text(), 'Login')]"),
            (By.XPATH, "//button[contains(text(), 'Sign In')]"),
            (By.CSS_SELECTOR, "button[type='submit']"),
            (By.CLASS_NAME, "login-button"),
            (By.ID, "login"),
            (By.ID, "loginButton"),
        ]
        
        login_button = None
        for by_type, selector in possible_button_selectors:
            try:
                login_button = driver.find_element(by_type, selector)
                print(f"   ✓ Found login button: {by_type} = {selector}")
                break
            except:
                pass
        
        if not login_button:
            print("   ✗ Could not find login button")
            print("\n   Available buttons:")
            buttons = driver.find_elements(By.TAG_NAME, "button")
            for i, btn in enumerate(buttons):
                print(f"      Button {i}: text={btn.text}, type={btn.get_attribute('type')}, class={btn.get_attribute('class')}")
            return
        
        print("\n5. Clicking login button...")
        login_button.click()
        time.sleep(5)
        
        driver.save_screenshot("/app/foxess_03_after_login.png")
        print("   Screenshot saved: foxess_03_after_login.png")
        print(f"   Current URL: {driver.current_url}")
        print(f"   Page title: {driver.title}")
        
        # Check if login was successful
        if "login" not in driver.current_url.lower():
            print("\n   ✓ Login appears successful!")
            
            # Try to extract some data
            print("\n6. Looking for data on the page...")
            time.sleep(3)
            
            # Save page source
            with open("/app/foxess_page_source.html", "w") as f:
                f.write(driver.page_source)
            print("   Page source saved: foxess_page_source.html")
            
            # Try to find data elements
            try:
                # Look for common solar data elements
                page_text = driver.page_source
                if "battery" in page_text.lower() or "power" in page_text.lower():
                    print("   ✓ Found energy-related data on page")
                    
                    # Try to intercept network requests (if we can see API calls)
                    logs = driver.get_log('performance')
                    api_calls = []
                    for entry in logs:
                        try:
                            log = json.loads(entry['message'])['message']
                            if 'Network.response' in log['method'] or 'Network.request' in log['method']:
                                url = log['params'].get('response', {}).get('url', '') or log['params'].get('request', {}).get('url', '')
                                if 'api' in url or 'device' in url:
                                    api_calls.append(url)
                        except:
                            pass
                    
                    if api_calls:
                        print(f"\n   Found API calls:")
                        for call in set(api_calls):
                            print(f"      - {call}")
            except Exception as e:
                print(f"   Note: Could not extract detailed data: {e}")
        else:
            print("\n   ✗ Login may have failed (still on login page)")
            
            # Check for error messages
            try:
                error_elements = driver.find_elements(By.CSS_SELECTOR, ".error, .alert, .warning, [class*='error']")
                if error_elements:
                    print("\n   Error messages found:")
                    for elem in error_elements:
                        if elem.text:
                            print(f"      - {elem.text}")
            except:
                pass
        
    except Exception as e:
        print(f"\n✗ Error: {e}")
        import traceback
        traceback.print_exc()
    
    finally:
        if driver:
            print("\n7. Closing browser...")
            driver.quit()


if __name__ == "__main__":
    test_selenium_login()
