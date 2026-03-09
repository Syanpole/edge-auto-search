"""
Scheduler for Auto Search System
Handles time-based scheduling for different accounts
"""

import json
import time
import logging
from datetime import datetime, timedelta
import schedule as schedule_lib

from auto_search import EdgeAutoSearch

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('scheduler.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


class SearchScheduler:
    """Manages scheduled search sessions for multiple accounts"""
    
    def __init__(self, config_path="config.json"):
        self.config_path = config_path
        self.config = self.load_config()
        self.auto_search = None
        
    def load_config(self):
        """Load configuration from JSON file"""
        with open(self.config_path, 'r') as f:
            return json.load(f)
    
    def run_account_session(self, account_index):
        """Run search session for specified account"""
        try:
            account = self.config["accounts"][account_index]
            logger.info(f"Starting scheduled session for {account['name']}")
            
            self.auto_search = EdgeAutoSearch(self.config_path)
            self.auto_search.run_for_account(account_index)
            
            logger.info(f"Completed scheduled session for {account['name']}")
        except Exception as e:
            logger.error(f"Error in scheduled session: {e}")
    
    def setup_schedules(self):
        """Setup scheduled jobs for each account based on config"""
        for idx, account in enumerate(self.config["accounts"]):
            schedule = account.get("schedule", {})
            start_hour = schedule.get("start_hour", 0)
            
            # Format time string (e.g., "00:05" for midnight + 5 minutes)
            # Add 5 minutes to avoid exactly midnight edge cases
            start_time = f"{start_hour:02d}:05"
            
            logger.info(f"Scheduling {account['name']} to run at {start_time}")
            
            # Create a closure to capture the current index
            def create_job(account_idx):
                return lambda: self.run_account_session(account_idx)
            
            schedule_lib.every().day.at(start_time).do(create_job(idx))
    
    def run_scheduler(self):
        """Run the scheduler continuously"""
        logger.info("=" * 50)
        logger.info("Auto Search Scheduler Started")
        logger.info("=" * 50)
        
        self.setup_schedules()
        
        # Show scheduled jobs
        logger.info("Scheduled jobs:")
        for job in schedule_lib.get_jobs():
            logger.info(f"  - {job}")
        
        logger.info("Waiting for scheduled times...")
        logger.info("Press Ctrl+C to stop")
        
        try:
            while True:
                schedule_lib.run_pending()
                time.sleep(60)  # Check every minute
        except KeyboardInterrupt:
            logger.info("Scheduler stopped by user")
    
    def run_now(self, account_index=None):
        """Run search session immediately"""
        if account_index is not None:
            self.run_account_session(account_index)
        else:
            # Run for current scheduled account
            current_hour = datetime.now().hour
            for idx, account in enumerate(self.config["accounts"]):
                schedule = account.get("schedule", {})
                start_hour = schedule.get("start_hour", 0)
                end_hour = schedule.get("end_hour", 24)
                
                if start_hour <= current_hour < end_hour:
                    self.run_account_session(idx)
                    return
            
            logger.info("No account scheduled for current time. Use --account to specify.")


def main():
    """Main entry point for scheduler"""
    import argparse
    
    parser = argparse.ArgumentParser(description="Auto Search Scheduler")
    parser.add_argument("--run-now", action="store_true", 
                       help="Run search session immediately instead of waiting for schedule")
    parser.add_argument("--account", type=int, choices=[0, 1],
                       help="Specify which account to run (0 for first, 1 for second)")
    parser.add_argument("--config", default="config.json",
                       help="Path to config file")
    args = parser.parse_args()
    
    scheduler = SearchScheduler(config_path=args.config)
    
    if args.run_now:
        scheduler.run_now(args.account)
    else:
        scheduler.run_scheduler()


if __name__ == "__main__":
    main()
