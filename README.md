# TradingView CEX Screener Telegram Bot

A simple bot that automatically takes screenshots of TradingView's CEX screener and sends them to Telegram.

## Features

- 📸 **Automatic Screenshots**: Takes screenshots of TradingView CEX screener
- 📅 **Flexible Scheduling**: Schedule screenshots at any time via Telegram commands
- 🤖 **Telegram Integration**: Sends screenshots directly to your Telegram chat
- 🗑️ **Auto Cleanup**: Automatically deletes screenshots after sending to save space
- 💾 **Login Persistence**: Saves your TradingView login for seamless operation

## Quick Setup

### 1. Install Python Requirements
```bash
pip install -r requirements.txt
```

### 2. Setup Telegram Bot
1. Message @BotFather on Telegram
2. Create a new bot with `/newbot`
3. Get your bot token
4. Get your chat ID by messaging @userinfobot

### 3. Configure Telegram
Edit `telegram_config.py` and add your credentials:
```python
TELEGRAM_CONFIG = {
    "enabled": True,
    "bot_token": "YOUR_BOT_TOKEN_HERE",
    "chat_id": "YOUR_CHAT_ID_HERE"
}
```

### 4. Run the Bot
```bash
python simple_telegram_bot.py
```

## Telegram Commands

### Screenshot Commands
- `/screenshot` - Take screenshot immediately

### Schedule Management
- `/schedule` - View current schedule
- `/addschedule HH:MM` - Add new scheduled time
- `/removeschedule HH:MM` - Remove scheduled time
- `/clearschedule` - Clear all scheduled times

### Information
- `/status` - Bot status
- `/help` - Show all commands

### Examples
```
/addschedule 14:30    → Add 2:30 PM screenshot
/addschedule 22:15    → Add 10:15 PM screenshot
/removeschedule 07:00 → Remove 7:00 AM screenshot
```

## Default Schedule

The bot starts with these default times (UTC+1):
- 07:00 (7:00 AM)
- 09:30 (9:30 AM)
- 17:00 (5:00 PM)

You can modify these anytime using Telegram commands!

## First Time Setup

1. Run the bot
2. The bot will open Chrome automatically
3. Log into your TradingView account manually
4. Close the browser - your login will be saved
5. The bot will now work automatically!

## Files Included

- `simple_telegram_bot.py` - Main bot file
- `telegram_sender.py` - Telegram integration
- `telegram_commands.py` - Command handling
- `telegram_config.py` - Telegram configuration
- `schedule_config.py` - Schedule settings
- `requirements.txt` - Python dependencies
- `START_BOT.bat` - Quick start script (Windows)
- `TELEGRAM_SETUP_GUIDE.txt` - Detailed Telegram setup

## Troubleshooting

**Bot won't start?**
- Make sure all requirements are installed: `pip install -r requirements.txt`
- Check your Telegram credentials in `telegram_config.py`

**Screenshots not working?**
- Make sure Chrome is installed
- Try running `/screenshot` command to test

**Login not saving?**
- Let the bot open Chrome, login manually, then close
- The login will be saved for future use

## Support

If you need help:
1. Check the log files for error messages
2. Make sure your Telegram bot token and chat ID are correct
3. Ensure Chrome browser is installed and updated

---

**Timezone**: All times are in UTC+1 (Europe/Berlin)
**Format**: Use 24-hour format (HH:MM) for all time commands