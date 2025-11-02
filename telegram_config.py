"""
Telegram Configuration for TradingView Bot
Fill in your Telegram bot credentials here
"""

# Telegram Bot Configuration
# You need to create a Telegram bot and get these values
TELEGRAM_CONFIG = {
    # Get this from @BotFather on Telegram
    "bot_token": "7059673705:AAEPdxG0FuVarZLc2fqURr9W3Qb2NPDIc2c",
    
    # Your chat ID or group chat ID where screenshots will be sent
    # Get this by messaging your bot and visiting: https://api.telegram.org/bot<YOUR_BOT_TOKEN>/getUpdates
    "chat_id": "1434650273",
    
    # Enable/disable Telegram sending
    "enabled": True,  # Set to True after configuring bot_token and chat_id
    
    # Message settings
    "send_message": True,  # Send text message with screenshot
    "message_template": "📊 TradingView Top 10 Gainers - {timestamp}\n\n🔍 Settings: Binance Perpetual USDT >250M Volume\n📈 Sorted by: Top Gainers",
    
    # Error handling
    "retry_attempts": 3,
    "retry_delay": 2  # seconds
}

# Quick Setup Instructions:
"""
TELEGRAM BOT SETUP STEPS:

1. Create a Telegram Bot:
   - Open Telegram and search for @BotFather
   - Send /newbot command
   - Choose a name and username for your bot
   - Copy the bot token (looks like: 123456789:ABCdefGHIjklMNOpqrsTUVwxyz)

2. Get Your Chat ID:
   - Send a message to your new bot
   - Visit: https://api.telegram.org/bot<YOUR_BOT_TOKEN>/getUpdates
   - Look for "chat":{"id": YOUR_CHAT_ID}
   - Copy the chat ID (can be positive or negative number)

3. Update This File:
   - Replace "YOUR_BOT_TOKEN_HERE" with your actual bot token
   - Replace "YOUR_CHAT_ID_HERE" with your actual chat ID
   - Set "enabled": True

4. Test:
   - Run the bot and it will send screenshots to Telegram automatically!

EXAMPLE:
TELEGRAM_CONFIG = {
    "bot_token": "123456789:ABCdefGHIjklMNOpqrsTUVwxyz",
    "chat_id": "987654321",
    "enabled": True,
    ...
}
"""
