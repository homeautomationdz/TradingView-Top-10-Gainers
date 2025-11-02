"""
Telegram Command Handler for TradingView Bot
Allows triggering screenshots via Telegram messages
"""

import threading
import time
import requests
from datetime import datetime
from telegram_config import TELEGRAM_CONFIG
# Import removed - using main bot instance instead


class TelegramCommandHandler:
    def __init__(self):
        self.bot_token = TELEGRAM_CONFIG["bot_token"]
        self.chat_id = TELEGRAM_CONFIG["chat_id"]
        self.base_url = f"https://api.telegram.org/bot{self.bot_token}"
        self.last_update_id = 0
        self.tradingview_bot = None  # Will be set by the main bot
        self.running = False
        
    def get_updates(self):
        """Get new messages from Telegram"""
        try:
            url = f"{self.base_url}/getUpdates"
            params = {
                "offset": self.last_update_id + 1,
                "timeout": 10
            }
            
            response = requests.get(url, params=params, timeout=15)
            if response.status_code == 200:
                return response.json()
            else:
                print(f"Error getting updates: {response.text}")
                return None
                
        except Exception as e:
            print(f"Error in get_updates: {str(e)}")
            return None
    
    def send_message(self, message):
        """Send a message to Telegram"""
        try:
            url = f"{self.base_url}/sendMessage"
            data = {
                "chat_id": self.chat_id,
                "text": message,
                "parse_mode": "HTML"
            }
            
            response = requests.post(url, data=data, timeout=30)
            return response.status_code == 200
            
        except Exception as e:
            print(f"Error sending message: {str(e)}")
            return False
    
    def handle_screenshot_command(self, message_text, user_name="User"):
        """Handle the /screenshot command"""
        print(f"Screenshot command received from {user_name}")
        
        # Send confirmation message
        self.send_message("📸 Taking screenshot now... Please wait...")
        
        try:
            # Take screenshot using the persistent bot
            if self.tradingview_bot:
                screenshot_path, telegram_sent = self.tradingview_bot.run_screenshot_session()
            else:
                # No bot instance available
                raise Exception("No TradingView bot instance available")
            
            if telegram_sent:
                success_msg = f"✅ Screenshot completed and sent!\n🗑️ File automatically deleted after sending"
            else:
                success_msg = f"✅ Screenshot completed!\n📁 Saved as: {screenshot_path.split('/')[-1]}\n⚠️ Note: Screenshot saved locally but Telegram sending failed"
            
            self.send_message(success_msg)
            print(f"Screenshot command completed for {user_name}")
            
        except Exception as e:
            error_msg = f"❌ Screenshot failed: {str(e)}"
            self.send_message(error_msg)
            print(f"Screenshot command failed for {user_name}: {str(e)}")
    
    def handle_help_command(self):
        """Handle the /help command"""
        help_text = """
🤖 <b>TradingView Bot Commands</b>

<b>📸 Screenshot Commands:</b>
• /screenshot - Take screenshot now

<b>📅 Schedule Management:</b>
• /schedule - View current schedule
• /addschedule HH:MM - Add new time
• /removeschedule HH:MM - Remove time
• /clearschedule - Clear all times

<b>ℹ️ Information:</b>
• /status - Bot status
• /help - Show this help

<b>⏰ Examples:</b>
• /addschedule 14:30 - Add 2:30 PM
• /removeschedule 07:00 - Remove 7:00 AM
• /addschedule 22:15 - Add 10:15 PM

<b>🌍 Timezone:</b> UTC+1 (Europe/Berlin)

<i>All times are in 24-hour format (HH:MM)</i>
        """
        self.send_message(help_text)
    
    def handle_schedule_command(self):
        """Handle the /schedule command"""
        current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        # Get current schedule from bot
        if self.tradingview_bot:
            schedule_info = self.tradingview_bot.get_current_schedule()
        else:
            schedule_info = "📅 Bot not available to check schedule"
        
        schedule_text = f"""
{schedule_info}

<b>Current Time:</b> {current_time}
<b>Status:</b> {'🟢 Active' if self.running else '🔴 Inactive'}

<b>📋 Schedule Management:</b>
• /addschedule HH:MM - Add new time
• /removeschedule HH:MM - Remove time  
• /clearschedule - Clear all times
• /screenshot - Take screenshot now

<i>Example: /addschedule 14:30</i>
        """
        self.send_message(schedule_text)
    
    def handle_status_command(self):
        """Handle the /status command"""
        current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        # Get schedule count from bot
        schedule_count = 0
        if self.tradingview_bot and hasattr(self.tradingview_bot, 'current_schedule'):
            schedule_count = len(self.tradingview_bot.current_schedule)
        
        status_text = f"""
🤖 <b>Bot Status</b>

<b>Status:</b> {'🟢 Running' if self.running else '🔴 Stopped'}
<b>Current Time:</b> {current_time}
<b>Telegram:</b> 🟢 Connected
<b>Scheduled Times:</b> {schedule_count}

<b>Available Commands:</b>
• /screenshot - Take screenshot now
• /schedule - Manage schedule
• /addschedule HH:MM - Add time
• /removeschedule HH:MM - Remove time
• /help - Show all commands
        """
        self.send_message(status_text)
    
    def handle_addschedule_command(self, time_str):
        """Handle the /addschedule command"""
        if not self.tradingview_bot:
            self.send_message("❌ Bot instance not available")
            return
        
        success, message = self.tradingview_bot.add_schedule_time(time_str)
        self.send_message(message)
        
        if success:
            # Show updated schedule
            schedule_info = self.tradingview_bot.get_current_schedule()
            self.send_message(f"📅 <b>Updated Schedule:</b>\n\n{schedule_info}")
    
    def handle_removeschedule_command(self, time_str):
        """Handle the /removeschedule command"""
        if not self.tradingview_bot:
            self.send_message("❌ Bot instance not available")
            return
        
        success, message = self.tradingview_bot.remove_schedule_time(time_str)
        self.send_message(message)
        
        if success:
            # Show updated schedule
            schedule_info = self.tradingview_bot.get_current_schedule()
            self.send_message(f"📅 <b>Updated Schedule:</b>\n\n{schedule_info}")
    
    def handle_clearschedule_command(self):
        """Handle the /clearschedule command"""
        if not self.tradingview_bot:
            self.send_message("❌ Bot instance not available")
            return
        
        success, message = self.tradingview_bot.clear_all_schedules()
        self.send_message(message)
        
        if success:
            self.send_message("⚠️ <b>All scheduled screenshots have been cleared!</b>\n\nUse /addschedule HH:MM to add new times or /schedule to see options.")
    
    def process_message(self, message):
        """Process incoming Telegram message"""
        try:
            text = message.get("text", "").strip()
            original_text = text  # Keep original case for time parsing
            text_lower = text.lower()
            user_name = message.get("from", {}).get("first_name", "User")
            chat_id = str(message.get("chat", {}).get("id", ""))
            
            # Only respond to messages from the configured chat
            if chat_id != str(self.chat_id):
                print(f"Ignoring message from unauthorized chat: {chat_id}")
                return
            
            print(f"Processing command: {text} from {user_name}")
            
            if text_lower == "/screenshot":
                # Run screenshot in separate thread to avoid blocking
                threading.Thread(target=self.handle_screenshot_command, args=(text, user_name)).start()
                
            elif text_lower == "/help" or text_lower == "/start":
                self.handle_help_command()
                
            elif text_lower == "/schedule":
                self.handle_schedule_command()
                
            elif text_lower == "/status":
                self.handle_status_command()
                
            elif text_lower == "/clearschedule":
                self.handle_clearschedule_command()
                
            elif text_lower.startswith("/addschedule"):
                # Extract time from command
                parts = original_text.split()
                if len(parts) == 2:
                    time_str = parts[1]
                    self.handle_addschedule_command(time_str)
                else:
                    self.send_message("❌ Usage: /addschedule HH:MM\n\nExample: /addschedule 14:30")
                    
            elif text_lower.startswith("/removeschedule"):
                # Extract time from command
                parts = original_text.split()
                if len(parts) == 2:
                    time_str = parts[1]
                    self.handle_removeschedule_command(time_str)
                else:
                    self.send_message("❌ Usage: /removeschedule HH:MM\n\nExample: /removeschedule 14:30")
                
            else:
                # Unknown command
                self.send_message("❓ Unknown command. Use /help to see available commands.")
                
        except Exception as e:
            print(f"Error processing message: {str(e)}")
    
    def start_listening(self):
        """Start listening for Telegram commands"""
        self.running = True
        print("Telegram command listener started...")
        print("Available commands: /screenshot, /schedule, /status, /help")
        
        while self.running:
            try:
                updates = self.get_updates()
                
                if updates and updates.get("ok"):
                    for update in updates.get("result", []):
                        self.last_update_id = update["update_id"]
                        
                        if "message" in update:
                            self.process_message(update["message"])
                
                time.sleep(2)  # Check for new messages every 2 seconds
                
            except KeyboardInterrupt:
                print("Command listener stopped by user")
                break
            except Exception as e:
                print(f"Error in command listener: {str(e)}")
                time.sleep(5)  # Wait before retrying
        
        self.running = False
    
    def stop_listening(self):
        """Stop listening for commands"""
        self.running = False


def test_commands():
    """Test function for Telegram commands"""
    print("Testing Telegram Commands...")
    
    handler = TelegramCommandHandler()
    
    # Send welcome message
    handler.send_message("🤖 TradingView Bot Commands are now active!\n\nUse /help to see available commands.")
    
    print("Commands test completed. Bot is ready to receive commands!")
    return handler


if __name__ == "__main__":
    # Test the command system
    handler = test_commands()
    
    try:
        # Start listening for commands
        handler.start_listening()
    except KeyboardInterrupt:
        print("Command handler stopped")
        handler.stop_listening()
