"""
Scheduling Configuration for TradingView Telegram Bot
Configure when to automatically take and send screenshots
"""

# Scheduling Configuration
SCHEDULE_CONFIG = {
    # Enable/disable scheduled mode
    "enabled": True,
    
    # Timezone (UTC+1 = Central European Time)
    "timezone": "Europe/Berlin",  # UTC+1 (CET/CEST)
    
    # Scheduled times (24-hour format in UTC+1)
    "scheduled_times": [
        "07:00",  # 7:00 AM UTC+1
        "09:30",  # 9:30 AM UTC+1  
        "17:00"   # 5:00 PM UTC+1
    ],
    
    # Days to run (Monday=0, Sunday=6)
    # None = run every day, or specify list like [0,1,2,3,4] for weekdays only
    "run_days": None,  # Run every day
    
    # Retry settings if screenshot fails
    "retry_on_failure": True,
    "retry_attempts": 3,
    "retry_delay_minutes": 5,
    
    # Logging
    "log_file": "scheduler.log",
    "verbose_logging": True
}

# Alternative timezone options (uncomment the one you want):
# "timezone": "Europe/Paris",      # UTC+1 (France, Spain, etc.)
# "timezone": "Europe/Rome",       # UTC+1 (Italy)
# "timezone": "Europe/Amsterdam",  # UTC+1 (Netherlands)
# "timezone": "Europe/Brussels",   # UTC+1 (Belgium)

# Example for different schedules:
"""
WEEKDAYS ONLY:
"run_days": [0,1,2,3,4],  # Monday to Friday

WEEKENDS ONLY:
"run_days": [5,6],  # Saturday and Sunday

SPECIFIC DAYS:
"run_days": [0,2,4],  # Monday, Wednesday, Friday

MORE TIMES:
"scheduled_times": [
    "07:00", "09:30", "12:00", 
    "15:30", "17:00", "20:00"
],
"""
