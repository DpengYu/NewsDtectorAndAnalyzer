from datetime import datetime, timedelta
from typing import Optional


def format_datetime(dt: Optional[datetime], format_str: str = "%Y-%m-%d %H:%M:%S") -> str:
    """Format datetime to string"""
    if not dt:
        return ""
    return dt.strftime(format_str)


def time_ago(dt: Optional[datetime]) -> str:
    """Get human readable time ago string"""
    if not dt:
        return "Never"

    now = datetime.utcnow()
    diff = now - dt

    if diff.days > 0:
        return f"{diff.days} day(s) ago"
    elif diff.seconds > 3600:
        hours = diff.seconds // 3600
        return f"{hours} hour(s) ago"
    elif diff.seconds > 60:
        minutes = diff.seconds // 60
        return f"{minutes} minute(s) ago"
    else:
        return "Just now"


def get_date_range(days: int) -> tuple:
    """Get start and end date for given number of days"""
    end_date = datetime.utcnow()
    start_date = end_date - timedelta(days=days)
    return start_date, end_date


def is_today(dt: Optional[datetime]) -> bool:
    """Check if datetime is today"""
    if not dt:
        return False

    today = datetime.utcnow().date()
    return dt.date() == today


def get_start_of_day(dt: Optional[datetime] = None) -> datetime:
    """Get start of day for given datetime or current datetime"""
    if not dt:
        dt = datetime.utcnow()

    return dt.replace(hour=0, minute=0, second=0, microsecond=0)


def get_start_of_week(dt: Optional[datetime] = None) -> datetime:
    """Get start of week for given datetime or current datetime"""
    if not dt:
        dt = datetime.utcnow()

    # Get Monday of current week
    days_since_monday = dt.weekday()
    monday = dt - timedelta(days=days_since_monday)
    return get_start_of_day(monday)