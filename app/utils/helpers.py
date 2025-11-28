from datetime import datetime, timedelta
from typing import Optional

def parse_date(date_string: Optional[str]) -> Optional[datetime]:
    """Parse date string to datetime object"""
    if not date_string:
        return None
    
    try:
        # Try ISO format first
        return datetime.fromisoformat(date_string.replace('Z', '+00:00'))
    except ValueError:
        try:
            # Try common formats
            for fmt in ['%Y-%m-%d', '%Y-%m-%d %H:%M:%S', '%d/%m/%Y']:
                try:
                    return datetime.strptime(date_string, fmt)
                except ValueError:
                    continue
        except Exception:
            pass
    
    return None

def format_datetime(dt: Optional[datetime]) -> Optional[str]:
    """Format datetime to ISO string"""
    if not dt:
        return None
    return dt.isoformat()

def days_until(dt: datetime) -> int:
    """Calculate days until a datetime"""
    if not dt:
        return None
    delta = dt - datetime.utcnow()
    return delta.days

def is_overdue(dt: datetime) -> bool:
    """Check if datetime is overdue"""
    if not dt:
        return False
    return dt < datetime.utcnow()

