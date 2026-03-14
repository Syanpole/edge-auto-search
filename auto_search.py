"""
Microsoft Edge Auto Search System
Automates Bing searches in Microsoft Edge for Microsoft Rewards
Uses Edge profiles (no login required - accounts stay signed in)
"""

import json
import time
import random
import logging
import threading
import subprocess
from datetime import datetime
from pathlib import Path

from selenium import webdriver
from selenium.webdriver.edge.options import Options as EdgeOptions
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException

from search_words import get_search_terms

BASE_DIR = Path(__file__).resolve().parent
DEFAULT_CONFIG_PATH = BASE_DIR / "config.json"
LOG_PATH = BASE_DIR / "auto_search.log"

# Mobile user-agents (Android/Chrome) - Bing counts these as mobile searches
MOBILE_USER_AGENTS = [
    "Mozilla/5.0 (Linux; Android 14; Pixel 8) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Mobile Safari/537.36",
    "Mozilla/5.0 (Linux; Android 13; Samsung Galaxy S23) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Mobile Safari/537.36",
    "Mozilla/5.0 (Linux; Android 14; Pixel 7 Pro) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/123.0.0.0 Mobile Safari/537.36",
    "Mozilla/5.0 (iPhone; CPU iPhone OS 17_4 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.4 Mobile/15E148 Safari/604.1",
    "Mozilla/5.0 (Linux; Android 13; OnePlus 11) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Mobile Safari/537.36",
]

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(LOG_PATH),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


class EdgeAutoSearch:
    """Handles automated Bing searches in Microsoft Edge using profiles"""
    
    def __init__(self, config_path=None):
        self.config_path = Path(config_path) if config_path else DEFAULT_CONFIG_PATH
        self.config = self.load_config(config_path)
        self.driver = None
        self.is_running = False
        self.stop_requested = False
        self.current_search = 0
        self.total_searches = 0
        self.status_callback = None
        
    def load_config(self, config_path):
        """Load configuration from JSON file"""
        if config_path is None:
            config_path = DEFAULT_CONFIG_PATH
        else:
            config_path = Path(config_path)
            if not config_path.is_absolute():
                config_path = BASE_DIR / config_path

        try:
            with open(config_path, 'r') as f:
                return json.load(f)
        except FileNotFoundError:
            logger.error(f"Config file not found: {config_path}")
            raise
        except json.JSONDecodeError:
            logger.error(f"Invalid JSON in config file: {config_path}")
            raise
    
    def reload_config(self):
        """Reload configuration from file"""
        self.config = self.load_config(self.config_path)
    
    def kill_edge(self):
        """Kill all running Edge processes so the profile is not locked"""
        try:
            subprocess.run(["taskkill", "/F", "/IM", "msedge.exe"],
                           capture_output=True, text=True)
            logger.info("Closed existing Edge processes")
            time.sleep(2)
        except Exception as e:
            logger.warning(f"Could not kill Edge processes: {e}")

    def setup_driver(self, profile_directory, headless=False, mobile=False):
        """Initialize the Edge WebDriver with specific profile (desktop or mobile)"""
        self.kill_edge()

        options = EdgeOptions()

        if headless:
            options.add_argument("--headless")

        options.add_argument("--disable-blink-features=AutomationControlled")
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
        options.add_argument("--disable-gpu")
        options.add_experimental_option("excludeSwitches", ["enable-automation"])
        options.add_experimental_option("useAutomationExtension", False)

        self.mobile_user_agent = None
        if mobile:
            self.mobile_user_agent = random.choice(MOBILE_USER_AGENTS)
            # Inject user-agent at launch level so the profile can't override it
            options.add_argument(f"--user-agent={self.mobile_user_agent}")
            options.add_argument("--window-size=390,844")
            logger.info(f"Mobile UA set: {self.mobile_user_agent[:80]}...")
        else:
            options.add_argument("--window-size=1920,1080")

        # Use Edge profile
        user_data_path = self.config["settings"].get("edge_user_data_path", "")
        if user_data_path and Path(user_data_path).exists():
            options.add_argument(f"--user-data-dir={user_data_path}")
            options.add_argument(f"--profile-directory={profile_directory}")
            logger.info(f"Using Edge profile: {profile_directory}")
        else:
            logger.warning("Edge user data path not found, using default profile")

        try:
            self.driver = webdriver.Edge(options=options)
            self.driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")

            if mobile:
                # CDP override — forces user-agent even if profile tries to restore its own
                self.driver.execute_cdp_cmd("Network.setUserAgentOverride", {
                    "userAgent": self.mobile_user_agent,
                    "platform": "Android"
                })
                # Set mobile viewport
                self.driver.execute_cdp_cmd("Emulation.setDeviceMetricsOverride", {
                    "width": 390,
                    "height": 844,
                    "deviceScaleFactor": 3.0,
                    "mobile": True
                })
                # Verify
                ua_check = self.driver.execute_script("return navigator.userAgent")
                logger.info(f"Active UA confirmed: {ua_check[:80]}...")

            logger.info("Edge WebDriver initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize Edge WebDriver: {e}")
            try:
                logger.info("Retrying without profile...")
                fallback_options = EdgeOptions()
                fallback_options.add_argument("--disable-blink-features=AutomationControlled")
                fallback_options.add_experimental_option("excludeSwitches", ["enable-automation"])
                fallback_options.add_experimental_option("useAutomationExtension", False)
                if mobile:
                    fallback_options.add_argument(f"--user-agent={self.mobile_user_agent}")
                    fallback_options.add_argument("--window-size=390,844")
                self.driver = webdriver.Edge(options=fallback_options)
                if mobile:
                    self.driver.execute_cdp_cmd("Network.setUserAgentOverride", {
                        "userAgent": self.mobile_user_agent,
                        "platform": "Android"
                    })
                    self.driver.execute_cdp_cmd("Emulation.setDeviceMetricsOverride", {
                        "width": 390, "height": 844,
                        "deviceScaleFactor": 3.0, "mobile": True
                    })
                logger.info("Edge WebDriver initialized (fallback - no profile)")
            except Exception as e2:
                logger.error(f"Fallback also failed: {e2}")
                raise e2

    def perform_search(self, search_term):
        """Perform a Bing search"""
        if self.stop_requested:
            return False
            
        try:
            # Navigate to Bing
            self.driver.get("https://www.bing.com/")
            time.sleep(random.uniform(1, 2))
            
            if self.stop_requested:
                return False
            
            # Find search box and enter search term
            search_box = WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.NAME, "q"))
            )
            search_box.clear()
            
            # Type the search term character by character (more human-like)
            for char in search_term:
                if self.stop_requested:
                    return False
                search_box.send_keys(char)
                time.sleep(random.uniform(0.05, 0.15))
            
            time.sleep(random.uniform(0.5, 1))
            search_box.send_keys(Keys.RETURN)
            
            # Wait for results to load
            time.sleep(random.uniform(2, 4))
            
            logger.info(f"Search completed: {search_term}")
            return True
            
        except Exception as e:
            logger.error(f"Search failed for '{search_term}': {e}")
            return False
    
    def update_status(self, message):
        """Update status via callback if set"""
        logger.info(message)
        if self.status_callback:
            try:
                self.status_callback(message)
            except:
                pass
    
    def run_search_session(self, account, callback=None, mobile=False):
        """Run a complete search session for an account using Edge profile"""
        self.status_callback = callback
        account_name = account["name"]
        profile_directory = account.get("profile_directory", "Default")
        mode_label = "[MOBILE]" if mobile else "[PC]"

        settings = self.config["settings"]
        if mobile:
            num_searches = settings.get("mobile_searches_per_session", 25)
        else:
            num_searches = settings.get("searches_per_session", 60)
        delay_min = settings.get("delay_between_searches_min", 5)
        delay_max = settings.get("delay_between_searches_max", 10)
        headless = settings.get("headless_mode", False)

        self.total_searches = num_searches
        self.current_search = 0
        self.is_running = True
        self.stop_requested = False

        self.update_status(f"{mode_label} Starting search session for {account_name}")

        try:
            self.update_status(f"{mode_label} Opening Edge with profile: {profile_directory}")
            self.setup_driver(profile_directory, headless=headless, mobile=mobile)
            
            # Get search terms
            search_terms = get_search_terms(num_searches)
            
            # Perform searches
            successful_searches = 0
            for i, term in enumerate(search_terms, 1):
                if self.stop_requested:
                    self.update_status("Search stopped by user")
                    break
                    
                self.current_search = i
                self.update_status(f"{mode_label} [{account_name}] Search {i}/{num_searches}: {term}")
                
                if self.perform_search(term):
                    successful_searches += 1
                
                # Random delay between searches
                if i < num_searches and not self.stop_requested:
                    delay = random.uniform(delay_min, delay_max)
                    self.update_status(f"Waiting {delay:.1f}s before next search...")
                    
                    # Check for stop during delay
                    for _ in range(int(delay * 10)):
                        if self.stop_requested:
                            break
                        time.sleep(0.1)
            
            self.update_status(f"{mode_label} [{account_name}] Completed {successful_searches}/{self.current_search} searches")
            return True

        except Exception as e:
            self.update_status(f"{mode_label} Search session failed: {e}")
            logger.error(f"Search session failed for {account_name}: {e}")
            return False
            
        finally:
            self.is_running = False
            self.close_driver()
    
    def stop(self):
        """Request to stop the current search session"""
        self.stop_requested = True
        self.update_status("Stop requested...")
    
    def close_driver(self):
        """Close the WebDriver"""
        if self.driver:
            try:
                self.driver.quit()
                logger.info("WebDriver closed")
            except Exception as e:
                logger.error(f"Error closing WebDriver: {e}")
            self.driver = None
    
    def get_current_account(self):
        """Get the account that should be active based on current time"""
        current_hour = datetime.now().hour
        
        for account in self.config["accounts"]:
            schedule = account.get("schedule", {})
            start_hour = schedule.get("start_hour", 0)
            end_hour = schedule.get("end_hour", 24)
            
            if start_hour <= current_hour < end_hour:
                return account
        
        return None
    
    def run_for_account(self, account_index, callback=None, mobile=False):
        """Run search session for a specific account by index"""
        if account_index < 0 or account_index >= len(self.config["accounts"]):
            logger.error(f"Invalid account index: {account_index}")
            return False

        account = self.config["accounts"][account_index]
        return self.run_search_session(account, callback, mobile=mobile)
    
    def get_accounts(self):
        """Get list of configured accounts"""
        return self.config.get("accounts", [])


def main():
    """Main function to run auto search"""
    import argparse
    
    parser = argparse.ArgumentParser(description="Microsoft Edge Auto Search")
    parser.add_argument("--account", type=int, help="Run for specific account (0 or 1)")
    parser.add_argument("--config", default="config.json", help="Path to config file")
    args = parser.parse_args()
    
    auto_search = EdgeAutoSearch(config_path=args.config)
    
    if args.account is not None:
        # Run for specific account
        auto_search.run_for_account(args.account)
    else:
        # Run for current scheduled account
        account = auto_search.get_current_account()
        if account:
            auto_search.run_search_session(account)
        else:
            logger.info("No account scheduled for current time")


if __name__ == "__main__":
    main()
