"""
Simple TradingView Telegram Bot
Works reliably without login persistence issues
"""

import os
import time
import schedule
import logging
import threading
from datetime import datetime
import pytz
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager
from telegram_sender import TelegramSender
from telegram_commands import TelegramCommandHandler
from schedule_config import SCHEDULE_CONFIG


class SimpleTradingViewBot:
    def __init__(self):
        self.telegram = TelegramSender()
        self.command_handler = TelegramCommandHandler()
        self.timezone = pytz.timezone(SCHEDULE_CONFIG["timezone"])
        self.running = False
        self.user_data_dir = os.path.join(os.getcwd(), "chrome_user_data")
        self.current_schedule = SCHEDULE_CONFIG["scheduled_times"].copy()  # Initialize schedule
        self.setup_logging()
        self.setup_directories()
        
    def setup_directories(self):
        """Create necessary directories"""
        if not os.path.exists("screenshots"):
            os.makedirs("screenshots")
        if not os.path.exists(self.user_data_dir):
            os.makedirs(self.user_data_dir)
    
    def setup_logging(self):
        """Setup logging"""
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler("bot.log"),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(__name__)
    
    def run_screenshot_session(self):
        """Run a complete screenshot session using the working clean bot logic"""
        driver = None
        try:
            self.logger.info("Starting screenshot session...")
            
            # Setup Chrome options with login persistence
            chrome_options = Options()
            
            # Add user data directory to save login
            chrome_options.add_argument(f"--user-data-dir={self.user_data_dir}")
            
            chrome_options.add_argument("--no-sandbox")
            chrome_options.add_argument("--disable-dev-shm-usage")
            chrome_options.add_argument("--disable-gpu")
            chrome_options.add_argument("--disable-extensions")
            chrome_options.add_argument("--window-size=1920,1080")
            chrome_options.add_argument("--disable-notifications")
            
            # Setup ChromeDriver
            service = Service(ChromeDriverManager().install())
            driver = webdriver.Chrome(service=service, options=chrome_options)
            driver.set_page_load_timeout(60)
            
            self.logger.info("Chrome WebDriver initialized")
            
            # Navigate to CEX screener
            self.logger.info("Navigating to TradingView CEX screener...")
            driver.get("https://www.tradingview.com/cex-screener/")
            
            # Wait for page to load
            time.sleep(10)  # Give extra time for data to load
            self.logger.info("TradingView CEX screener loaded")
            
            # Scroll to top
            driver.execute_script("window.scrollTo(0, 0);")
            time.sleep(2)
            
            # Generate filename with timestamp
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"tradingview_cex_screener_{timestamp}.png"
            filepath = os.path.join("screenshots", filename)
            
            # Take screenshot
            driver.save_screenshot(filepath)
            self.logger.info(f"Screenshot saved: {filepath}")
            
            # Send to Telegram
            telegram_sent = self.send_to_telegram(filepath)
            
            self.logger.info("Screenshot session completed!")
            return filepath, telegram_sent
            
        except Exception as e:
            self.logger.error(f"Error in screenshot session: {str(e)}")
            raise
        
        finally:
            if driver:
                driver.quit()
                self.logger.info("Browser closed")
    
    def send_to_telegram(self, screenshot_path):
        """Send screenshot to Telegram and delete it after successful sending"""
        try:
            success, result = self.telegram.send_screenshot_with_message(screenshot_path)
            
            if success:
                self.logger.info("Screenshot sent to Telegram successfully!")
                
                # Delete the screenshot file after successful sending
                try:
                    if os.path.exists(screenshot_path):
                        os.remove(screenshot_path)
                        self.logger.info(f"Screenshot file deleted: {screenshot_path}")
                    else:
                        self.logger.warning(f"Screenshot file not found for deletion: {screenshot_path}")
                except Exception as delete_error:
                    self.logger.warning(f"Failed to delete screenshot file {screenshot_path}: {str(delete_error)}")
                
            else:
                self.logger.warning(f"Failed to send to Telegram: {result}")
                self.logger.info(f"Screenshot file kept due to failed sending: {screenshot_path}")
            
            return success
        except Exception as e:
            self.logger.error(f"Error sending to Telegram: {str(e)}")
            self.logger.info(f"Screenshot file kept due to error: {screenshot_path}")
            return False
    
    def take_scheduled_screenshot(self):
        """Take screenshot with retry logic for scheduled runs"""
        current_time = self.get_current_time()
        self.logger.info(f"Starting scheduled screenshot at {current_time.strftime('%Y-%m-%d %H:%M:%S %Z')}")
        
        max_attempts = SCHEDULE_CONFIG["retry_attempts"]
        
        for attempt in range(max_attempts):
            try:
                self.logger.info(f"Screenshot attempt {attempt + 1}/{max_attempts}")
                
                screenshot_path, telegram_sent = self.run_screenshot_session()
                
                self.logger.info(f"Screenshot saved: {screenshot_path}")
                if telegram_sent:
                    self.logger.info("Screenshot sent to Telegram successfully!")
                else:
                    self.logger.warning("Failed to send screenshot to Telegram")
                
                # Success - break out of retry loop
                break
                
            except Exception as e:
                self.logger.error(f"Attempt {attempt + 1} failed: {str(e)}")
                
                if attempt < max_attempts - 1:
                    retry_delay = SCHEDULE_CONFIG["retry_delay_minutes"]
                    self.logger.info(f"Retrying in {retry_delay} minutes...")
                    time.sleep(retry_delay * 60)
                else:
                    self.logger.error(f"All {max_attempts} attempts failed")
    
    def get_current_time(self):
        """Get current time in configured timezone"""
        return datetime.now(self.timezone)
    
    def setup_schedule(self):
        """Setup the scheduled times"""
        self.logger.info("Setting up scheduled screenshot times...")
        
        # Use the already initialized current_schedule
        for scheduled_time in self.current_schedule:
            schedule.every().day.at(scheduled_time).do(self.take_scheduled_screenshot)
            self.logger.info(f"Scheduled screenshot at {scheduled_time} {SCHEDULE_CONFIG['timezone']}")
    
    def add_schedule_time(self, time_str):
        """Add a new scheduled time"""
        try:
            # Validate time format
            from datetime import datetime
            datetime.strptime(time_str, "%H:%M")
            
            if time_str not in self.current_schedule:
                self.current_schedule.append(time_str)
                schedule.every().day.at(time_str).do(self.take_scheduled_screenshot)
                self.logger.info(f"Added new scheduled time: {time_str}")
                return True, f"Added scheduled screenshot at {time_str} UTC+1"
            else:
                return False, f"Time {time_str} is already scheduled"
                
        except ValueError:
            return False, "Invalid time format. Use HH:MM (24-hour format)"
    
    def remove_schedule_time(self, time_str):
        """Remove a scheduled time"""
        if time_str in self.current_schedule:
            self.current_schedule.remove(time_str)
            
            # Clear and rebuild schedule
            schedule.clear()
            for remaining_time in self.current_schedule:
                schedule.every().day.at(remaining_time).do(self.take_scheduled_screenshot)
            
            self.logger.info(f"Removed scheduled time: {time_str}")
            return True, f"Removed scheduled screenshot at {time_str}"
        else:
            return False, f"Time {time_str} was not in the schedule"
    
    def clear_all_schedules(self):
        """Clear all scheduled times"""
        schedule.clear()
        self.current_schedule.clear()
        self.logger.info("All scheduled times cleared")
        return True, "All scheduled screenshots cleared"
    
    def get_current_schedule(self):
        """Get current schedule as formatted string"""
        if not self.current_schedule:
            return "No scheduled screenshots currently set"
        
        schedule_text = "<b>Current Schedule (UTC+1):</b>\n\n"
        for time_str in sorted(self.current_schedule):
            schedule_text += f"• {time_str}\n"
        
        schedule_text += f"\n<b>Timezone:</b> {SCHEDULE_CONFIG['timezone']}"
        schedule_text += f"\n<b>Total:</b> {len(self.current_schedule)} scheduled times"
        
        return schedule_text
    
    def start_command_listener(self):
        """Start the Telegram command listener in a separate thread"""
        def run_listener():
            try:
                # Update command handler to use this bot instance
                self.command_handler.tradingview_bot = self
                self.command_handler.start_listening()
            except Exception as e:
                self.logger.error(f"Command listener error: {str(e)}")
        
        command_thread = threading.Thread(target=run_listener, daemon=True)
        command_thread.start()
        self.logger.info("Telegram command listener started")
        
        # Send startup message
        try:
            self.telegram.send_message(
                "🤖 <b>Simple TradingView CEX Bot Started!</b>\n\n"
                "📅 <b>Scheduled Times (UTC+1):</b>\n"
                "• 07:00 (Morning)\n"
                "• 09:30 (Market Opening)\n"
                "• 17:00 (Market Close)\n\n"
                "💬 <b>Commands:</b>\n"
                "• /screenshot - Take screenshot now\n"
                "• /schedule - View schedule\n"
                "• /status - Bot status\n"
                "• /help - Show help\n\n"
                "✅ Bot is ready and working!"
            )
        except Exception as e:
            self.logger.warning(f"Could not send startup message: {str(e)}")
    
    def run_scheduler(self):
        """Run the scheduler with command support"""
        self.running = True
        
        self.logger.info("=" * 60)
        self.logger.info("Simple TradingView CEX Telegram Bot Starting...")
        self.logger.info("Features: Reliable Screenshots + Telegram Commands")
        self.logger.info("=" * 60)
        
        # Setup scheduled times
        self.setup_schedule()
        
        # Start command listener
        self.start_command_listener()
        
        self.logger.info("Bot is running reliably!")
        self.logger.info("Send /help to your Telegram bot to see available commands")
        self.logger.info("Press Ctrl+C to stop.")
        
        try:
            while self.running:
                schedule.run_pending()
                time.sleep(60)  # Check every minute
                
        except KeyboardInterrupt:
            self.logger.info("Bot stopped by user")
            self.running = False
            self.command_handler.stop_listening()
        except Exception as e:
            self.logger.error(f"Scheduler error: {str(e)}")
            self.running = False


def main():
    print("Simple TradingView CEX Telegram Bot")
    print("=" * 50)
    print("Features:")
    print("- Reliable CEX screener screenshots")
    print("- Scheduled screenshots: 7:00, 9:30, 17:00 UTC+1")
    print("- Telegram commands: /screenshot, /schedule, /status, /help")
    print("- No login persistence issues!")
    print("=" * 50)
    
    bot = SimpleTradingViewBot()
    
    import sys
    if len(sys.argv) > 1 and sys.argv[1] == "test":
        print("Running test screenshot...")
        try:
            screenshot_path, telegram_sent = bot.run_screenshot_session()
            print(f"Test completed! Screenshot: {screenshot_path}")
            print(f"Telegram: {'Sent successfully' if telegram_sent else 'Failed to send'}")
        except Exception as e:
            print(f"Test failed: {str(e)}")
    else:
        print("Starting simple bot...")
        bot.run_scheduler()


if __name__ == "__main__":
    main()
