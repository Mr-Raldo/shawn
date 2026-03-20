"""Utility modules"""
import re
from datetime import datetime


def parse_datetime(value: str) -> datetime:
    """Parse ISO datetime string, handling variable-length fractional seconds.

    Python < 3.11 fromisoformat() only accepts 3 or 6 fractional-second digits.
    Supabase can return timestamps with any number of digits (e.g. 5), so we
    normalise them to 6 before parsing.
    """
    value = value.replace('Z', '+00:00')
    value = re.sub(r'\.(\d+)', lambda m: '.' + m.group(1).ljust(6, '0')[:6], value)
    return datetime.fromisoformat(value)
