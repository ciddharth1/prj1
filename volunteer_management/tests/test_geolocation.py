import os
import time
from django.test import LiveServerTestCase, tag
from django.contrib.auth import get_user_model
from django.contrib.staticfiles.testing import StaticLiveServerTestCase
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.keys import Keys
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from selenium.webdriver.chrome.options import Options as ChromeOptions
from selenium.webdriver.firefox.options import Options as FirefoxOptions
from selenium.webdriver.edge.options import Options as EdgeOptions

class GeolocationTestMixin(StaticLiveServerTestCase):
    """Mixin for geolocation test cases"""
    
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        # Use the live server URL from the test case
        cls.live_server_url = 'http://localhost:8001'  # Using the manually started server
        
        # Create a test user
        User = get_user_model()
        cls.username = 'testuser_geo'
        cls.password = 'testpass123'
        
        # Delete user if it already exists
        User.objects.filter(username=cls.username).delete()
        
        # Create the test user
        cls.user = User.objects.create_user(
            username=cls.username,
            email='test_geo@example.com',
            password=cls.password
        )
        
        # Set up the browser
        cls.setup_browser()
        
        # Set a larger window size for better visibility
        cls.browser.set_window_size(1200, 800)
        
    @classmethod
    def tearDownClass(cls):
        cls.browser.quit()
        super().tearDownClass()
    
    def setUp(self):
        # Log in before each test
        login_url = f"{self.live_server_url}/accounts/login/"
        print(f"\nNavigating to login page: {login_url}")
        self.browser.get(login_url)
        
        # Print current URL and page source for debugging
        print(f"Current URL: {self.browser.current_url}")
        print(f"Page title: {self.browser.title}")
        
        try:
            # Wait for the login form to be present
            WebDriverWait(self.browser, 10).until(
                EC.presence_of_element_located((By.TAG_NAME, 'form'))
            )
            
            # Save the page source before login for debugging
            with open('before_login.html', 'w', encoding='utf-8') as f:
                f.write(self.browser.page_source)
            print("Saved before_login.html with page source")
            
            # Get form elements
            form = self.browser.find_element(By.TAG_NAME, 'form')
            username_input = form.find_element(By.NAME, 'username')
            password_input = form.find_element(By.NAME, 'password')
            csrf_input = form.find_element(By.NAME, 'csrfmiddlewaretoken')
            csrf_token = csrf_input.get_attribute('value')
            
            print(f"Found form with CSRF token: {csrf_token}")
            
            # Fill in the form
            username_field = form.find_element(By.NAME, 'username')
            password_field = form.find_element(By.NAME, 'password')
            
            print(f"Filling in username: {self.username}")
            username_field.clear()
            username_field.send_keys(self.username)
            
            print("Filling in password")
            password_field.clear()
            password_field.send_keys('testpass123')
            
            # Add CSRF token to cookies
            print(f"Adding CSRF token to cookies: {csrf_token}")
            self.browser.add_cookie({
                'name': 'csrftoken',
                'value': csrf_token,
                'path': '/',
                'secure': False,
                'httpOnly': False
            })
            
            # Take a screenshot before form submission
            print("Taking screenshot before form submission")
            self.browser.save_screenshot('before_login_submit.png')
            
            # Submit the form by clicking the submit button with class 'btn-success'
            print("Looking for submit button...")
            submit_buttons = self.browser.find_elements(By.CSS_SELECTOR, 'button.btn-success, input[type="submit"]')
            print(f"Found {len(submit_buttons)} submit buttons")
            
            if not submit_buttons:
                raise Exception("No submit button found on the page")
                
            submit_button = submit_buttons[0]
            print(f"Clicking submit button with text: {submit_button.text}")
            
            # Try JavaScript click as a fallback
            try:
                submit_button.click()
            except Exception as e:
                print(f"Standard click failed, trying JavaScript click: {str(e)}")
                self.browser.execute_script("arguments[0].click();", submit_button)
            
            # Wait for login to complete - check for redirect
            print("Waiting for login to complete...")
            
            # Wait for any redirect to complete with a longer timeout
            try:
                WebDriverWait(self.browser, 15).until(
                    lambda d: "/accounts/login/" not in d.current_url
                )
                print(f"After login, redirected to: {self.browser.current_url}")
                
                # Check if we were redirected to the login page again (failed login)
                if "/accounts/login/" in self.browser.current_url:
                    raise Exception("Login failed - redirected back to login page")
                    
            except TimeoutException:
                # Check if we're still on the login page (login failed)
                if "/accounts/login/" in self.browser.current_url:
                    print("Login failed - still on login page")
                    # Check for error messages
                    try:
                        error_message = self.browser.find_element(By.CLASS_NAME, 'errorlist')
                        print(f"Login error: {error_message.text}")
                    except NoSuchElementException:
                        print("No error message found")
                    
                    # Save the page source for debugging
                    with open('login_failed.html', 'w', encoding='utf-8') as f:
                        f.write(self.browser.page_source)
                    print("Saved login_failed.html with page source")
                    
                    # Take a screenshot of the failed login page
                    self.browser.save_screenshot('login_failed.png')
                    print("Screenshot saved as login_failed.png")
                    
                    raise Exception("Login failed - check login_failed.html and login_failed.png for details")
                raise
            
            # Wait for login to complete and redirect to profile page
            print("Waiting for login to complete...")
            
            # First wait for any redirect to complete
            WebDriverWait(self.browser, 10).until(
                lambda d: "/accounts/profile/" in d.current_url or "/volunteer/profile/" in d.current_url
            )
            
            print(f"After login, current URL: {self.browser.current_url}")
            print(f"Page title: {self.browser.title}")
            
            # Save page source for debugging
            with open('after_login.html', 'w', encoding='utf-8') as f:
                f.write(self.browser.page_source)
            print("Saved after_login.html with page source")
            
            # Now look for the location map with a more flexible approach
            print("Looking for location map...")
            try:
                # First try with a short timeout
                WebDriverWait(self.browser, 5).until(
                    EC.presence_of_element_located((By.ID, 'location-map'))
                )
                print("Location map found!")
            except TimeoutException:
                # If not found, try alternative selectors or page elements
                print("Location map not found with ID 'location-map', trying alternatives...")
                try:
                    # Try to find any map container
                    map_element = self.browser.find_element(By.CSS_SELECTOR, '.map, .leaflet-container, [id*="map"]')
                    print(f"Found map element with class: {map_element.get_attribute('class')}")
                    # Update the map ID for future use
                    self.browser.execute_script("arguments[0].id = 'location-map';", map_element)
                except NoSuchElementException:
                    print("No map element found on the page")
                    # Take a screenshot to see what's on the page
                    self.browser.save_screenshot('no_map_found.png')
                    print("Screenshot saved as no_map_found.png")
                    raise
            
            # Take a screenshot for debugging
            self.browser.save_screenshot('login_success.png')
            print("Screenshot saved as login_success.png")
            
        except Exception as e:
            # Save page source and screenshot on error
            with open('page_source.html', 'w', encoding='utf-8') as f:
                f.write(self.browser.page_source)
            self.browser.save_screenshot('login_error.png')
            print("Error during login!")
            print(f"Page source saved as page_source.html")
            print(f"Screenshot saved as login_error.png")
            print(f"Error details: {str(e)}")
            raise
    
    def test_geolocation_button(self):
        """Test that the geolocation button works and updates the map"""
        try:
            # Find and click the geolocation button
            print("Looking for geolocation button...")
            geolocate_btn = WebDriverWait(self.browser, 10).until(
                EC.element_to_be_clickable((By.ID, 'geolocate-btn'))
            )
            print("Clicking geolocation button...")
            geolocate_btn.click()
            
            # Wait for the map to update with the new location
            print("Waiting for location update...")
            time.sleep(3)  # Give more time for the map to update
            
            # Take a screenshot after clicking the button
            self.browser.save_screenshot('after_geolocation_click.png')
            print("Screenshot saved as after_geolocation_click.png")
            
            # Check that the address field was updated
            print("Checking address field...")
            address_field = self.browser.find_element(By.NAME, 'address')
            address_value = address_field.get_attribute('value')
            print(f"Address field value: {address_value}")
            self.assertNotEqual(address_value, '')
            
            # Check that the hidden lat/lng fields were updated
            print("Checking latitude/longitude fields...")
            lat_field = self.browser.find_element(By.NAME, 'latitude')
            lng_field = self.browser.find_element(By.NAME, 'longitude')
            
            lat_value = lat_field.get_attribute('value')
            lng_value = lng_field.get_attribute('value')
            print(f"Latitude: {lat_value}, Longitude: {lng_value}")
            
            self.assertNotEqual(lat_value, '')
            self.assertNotEqual(lng_value, '')
            
        except Exception as e:
            # Save page source and screenshot on error
            with open('geolocation_error.html', 'w', encoding='utf-8') as f:
                f.write(self.browser.page_source)
            self.browser.save_screenshot('geolocation_error.png')
            print("Error during geolocation test!")
            print(f"Page source saved as geolocation_error.html")
            print(f"Screenshot saved as geolocation_error.png")
            raise
    
    def test_map_click_updates_location(self):
        """Test that clicking on the map updates the location"""
        # Get the map element
        map_element = self.browser.find_element(By.ID, 'location-map')
        
        # Click on the map (offset from top-left corner)
        action = ActionChains(self.browser)
        action.move_to_element_with_offset(map_element, 100, 100).click().perform()
        
        # Wait for the geocoding to complete
        time.sleep(1)
        
        # Check that the address field was updated
        address_field = self.browser.find_element(By.NAME, 'address')
        self.assertNotEqual(address_field.get_attribute('value'), '')
        
        # Check that the hidden lat/lng fields were updated
        lat_field = self.browser.find_element(By.NAME, 'latitude')
        lng_field = self.browser.find_element(By.NAME, 'longitude')
        self.assertNotEqual(lat_field.get_attribute('value'), '')
        self.assertNotEqual(lng_field.get_attribute('value'), '')


@tag('chrome')
class ChromeGeolocationTest(GeolocationTestMixin, LiveServerTestCase):
    """Test geolocation functionality in Chrome"""
    
    @classmethod
    def setup_browser(cls):
        chrome_options = ChromeOptions()
        if os.environ.get('GITHUB_ACTIONS') == 'true':
            chrome_options.add_argument('--headless')
            chrome_options.add_argument('--disable-gpu')
            chrome_options.add_argument('--no-sandbox')
            chrome_options.add_argument('--disable-dev-shm-usage')
        
        # Mock geolocation for testing
        chrome_options.add_experimental_option("prefs", {
            "profile.default_content_setting_values.geolocation": 1,  # Allow geolocation
        })
        
        # Set a mock position (New York City)
        mock_location = {
            "latitude": 40.7128,
            "longitude": -74.0060,
            "accuracy": 100
        }
        
        chrome_options.add_experimental_option("mobileEmulation", {
            "deviceMetrics": {"width": 375, "height": 812, "pixelRatio": 3.0},
            "userAgent": "Mozilla/5.0 (iPhone; CPU iPhone OS 11_0 like Mac OS X) AppleWebKit/604.1.38 (KHTML, like Gecko) Version/11.0 Mobile/15A372 Safari/604.1"
        })
        
        cls.browser = webdriver.Chrome(options=chrome_options)
        
        # Override the geolocation
        cls.browser.execute_cdp_cmd(
            "Emulation.setGeolocationOverride",
            mock_location
        )


@tag('firefox')
class FirefoxGeolocationTest(GeolocationTestMixin, LiveServerTestCase):
    """Test geolocation functionality in Firefox"""
    
    @classmethod
    def setup_browser(cls):
        firefox_options = FirefoxOptions()
        if os.environ.get('GITHUB_ACTIONS') == 'true':
            firefox_options.add_argument('--headless')
        
        # Set a mock position (New York City)
        mock_location = {
            "latitude": 40.7128,
            "longitude": -74.0060,
            "accuracy": 100
        }
        
        profile = webdriver.FirefoxProfile()
        # Accept the security prompt for geolocation
        profile.set_preference("geo.prompt.testing", True)
        profile.set_preference("geo.prompt.testing.allow", True)
        profile.set_preference("geo.provider.testing", True)
        profile.set_preference("geo.wifi.uri", f'data:application/json,{{"location": {{"lat": {mock_location["latitude"]}, "lng": {mock_location["longitude"]}}}, "accuracy": {mock_location["accuracy"]}')
        
        cls.browser = webdriver.Firefox(firefox_profile=profile, options=firefox_options)


@tag('edge')
class EdgeGeolocationTest(GeolocationTestMixin, LiveServerTestCase):
    """Test geolocation functionality in Microsoft Edge"""
    
    @classmethod
    def setup_browser(cls):
        edge_options = EdgeOptions()
        if os.environ.get('GITHUB_ACTIONS') == 'true':
            edge_options.add_argument('--headless')
            edge_options.add_argument('--disable-gpu')
            edge_options.add_argument('--no-sandbox')
            edge_options.add_argument('--disable-dev-shm-usage')
        
        # Mock geolocation for testing
        mock_location = {
            "latitude": 40.7128,
            "longitude": -74.0060,
            "accuracy": 100
        }
        
        edge_options.add_experimental_option("prefs", {
            "profile.default_content_setting_values.geolocation": 1,  # Allow geolocation
        })
        
        cls.browser = webdriver.Edge(options=edge_options)
        
        # Override the geolocation (works in newer versions of Selenium with Edge)
        try:
            cls.browser.execute_cdp_cmd(
                "Emulation.setGeolocationOverride",
                mock_location
            )
        except:
            # If CDP command fails, we'll have to skip the geolocation test
            pass
