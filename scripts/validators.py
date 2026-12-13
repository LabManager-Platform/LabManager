"""Reusable, strict input validators for LabManager request handlers."""
from datetime import date
import math
import re


def clean_text(value, max_length):
    """Return trimmed non-empty text within a limit, or None when invalid."""
    if not isinstance(value, str):
        return None
    value = value.strip()
    if not value or len(value) > max_length or "\x00" in value:
        return None
    return value


def valid_iso_date(value):
    """Return whether value is a calendar date accepted by date.fromisoformat."""
    try:
        date.fromisoformat(value)
        return True
    except (TypeError, ValueError):
        return False


def parse_positive_int(value):
    """Parse a positive ASCII decimal integer; reject signs and non-decimal input."""
    if not isinstance(value, str):
        raise ValueError("A positive integer is required.")
    value = value.strip()
    if not re.fullmatch(r"[0-9]{1,18}", value):
        raise ValueError("A positive integer is required.")
    parsed = int(value)
    if parsed <= 0:
        raise ValueError("A positive integer is required.")
    return parsed


def parse_finite_float(value):
    """Parse a finite numeric value, rejecting NaN and infinities."""
    if not isinstance(value, str) or not value.strip():
        raise ValueError("A numeric value is required.")
    try:
        parsed = float(value.strip())
    except ValueError as error:
        raise ValueError("A numeric value is required.") from error
    if not math.isfinite(parsed):
        raise ValueError("A finite numeric value is required.")
    return parsed


def parse_optional_finite_float(value):
    """Parse an optional finite number; an empty field maps to None."""
    if value is None or (isinstance(value, str) and not value.strip()):
        return None
    return parse_finite_float(value)


def valid_reference_range(lower, upper):
    """Return False only when both bounds exist and lower exceeds upper."""
    return lower is None or upper is None or lower <= upper
