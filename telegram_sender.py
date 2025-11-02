"""
Telegram Integration for TradingView Bot
Handles sending screenshots and messages to Telegram
"""

import requests
import time
from datetime import datetime
from telegram_config import TELEGRAM_CONFIG


class TelegramSender:
    def __init__(self):
        self.bot_token = TELEGRAM_CONFIG["bot_token"]
        self.chat_id = TELEGRAM_CONFIG["chat_id"]
        self.enabled = TELEGRAM_CONFIG["enabled"]
        self.base_url = f"https://api.telegram.org/bot{self.bot_token}"
    
    def is_configured(self):
        """Check if Telegram is properly configured"""
        if not self.enabled:
            return False, "Telegram sending is disabled in config"
        
        if self.bot_token == "YOUR_BOT_TOKEN_HERE":
            return False, "Bot token not configured"
        
        if self.chat_id == "YOUR_CHAT_ID_HERE":
            return False, "Chat ID not configured"
        
        return True, "Telegram is configured"
    
    def send_message(self, message):
        """Send a text message to Telegram"""
        if not self.enabled:
            return False, "Telegram disabled"
        
        url = f"{self.base_url}/sendMessage"
        data = {
            "chat_id": self.chat_id,
            "text": message,
            "parse_mode": "HTML"
        }
        
        try:
            response = requests.post(url, data=data, timeout=30)
            if response.status_code == 200:
                return True, "Message sent successfully"
            else:
                return False, f"Failed to send message: {response.text}"
        except Exception as e:
            return False, f"Error sending message: {str(e)}"
    
    def send_photo(self, photo_path, caption=""):
        """Send a photo to Telegram"""
        if not self.enabled:
            return False, "Telegram disabled"
        
        url = f"{self.base_url}/sendPhoto"
        
        try:
            with open(photo_path, 'rb') as photo:
                files = {'photo': photo}
                data = {
                    'chat_id': self.chat_id,
                    'caption': caption,
                    'parse_mode': 'HTML'
                }
                
                response = requests.post(url, files=files, data=data, timeout=60)
                
            if response.status_code == 200:
                return True, "Photo sent successfully"
            else:
                return False, f"Failed to send photo: {response.text}"
                
        except FileNotFoundError:
            return False, f"Photo file not found: {photo_path}"
        except Exception as e:
            return False, f"Error sending photo: {str(e)}"
    
    def send_screenshot_with_message(self, screenshot_path):
        """Send screenshot with formatted message"""
        if not self.enabled:
            print("Telegram sending is disabled")
            return False, "Telegram disabled"
        
        # Check configuration
        is_configured, config_message = self.is_configured()
        if not is_configured:
            print(f"Telegram not configured: {config_message}")
            return False, config_message
        
        # Prepare message
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        message = TELEGRAM_CONFIG["message_template"].format(timestamp=timestamp)
        
        # Try sending with retries
        max_attempts = TELEGRAM_CONFIG["retry_attempts"]
        retry_delay = TELEGRAM_CONFIG["retry_delay"]
        
        for attempt in range(max_attempts):
            try:
                print(f"Sending screenshot to Telegram (attempt {attempt + 1}/{max_attempts})...")
                
                # Send photo with caption
                success, result = self.send_photo(screenshot_path, message)
                
                if success:
                    print("Screenshot sent to Telegram successfully!")
                    return True, "Screenshot sent successfully"
                else:
                    print(f"Failed to send screenshot: {result}")
                    if attempt < max_attempts - 1:
                        print(f"Retrying in {retry_delay} seconds...")
                        time.sleep(retry_delay)
                    
            except Exception as e:
                error_msg = f"Error on attempt {attempt + 1}: {str(e)}"
                print(error_msg)
                if attempt < max_attempts - 1:
                    print(f"Retrying in {retry_delay} seconds...")
                    time.sleep(retry_delay)
        
        return False, f"Failed to send after {max_attempts} attempts"
    
    def test_connection(self):
        """Test Telegram bot connection"""
        if not self.enabled:
            return False, "Telegram is disabled in config"
        
        is_configured, config_message = self.is_configured()
        if not is_configured:
            return False, config_message
        
        try:
            # Test with getMe API call
            url = f"{self.base_url}/getMe"
            response = requests.get(url, timeout=10)
            
            if response.status_code == 200:
                bot_info = response.json()
                if bot_info.get("ok"):
                    bot_name = bot_info["result"]["first_name"]
                    return True, f"Connected to bot: {bot_name}"
                else:
                    return False, "Invalid bot token"
            else:
                return False, f"Connection failed: {response.text}"
                
        except Exception as e:
            return False, f"Connection error: {str(e)}"


def test_telegram_setup():
    """Test function to verify Telegram setup"""
    print("Testing Telegram Configuration...")
    print("=" * 50)
    
    sender = TelegramSender()
    
    # Test configuration
    is_configured, message = sender.is_configured()
    print(f"Configuration: {message}")
    
    if not is_configured:
        print("\nTo setup Telegram:")
        print("1. Edit telegram_config.py")
        print("2. Add your bot token and chat ID")
        print("3. Set enabled = True")
        return False
    
    # Test connection
    connected, conn_message = sender.test_connection()
    print(f"Connection: {conn_message}")
    
    if connected:
        # Send test message
        test_success, test_message = sender.send_message("🤖 TradingView Bot Test - Telegram integration working!")
        print(f"Test message: {test_message}")
        return test_success
    
    return False


if __name__ == "__main__":
    test_telegram_setup()
