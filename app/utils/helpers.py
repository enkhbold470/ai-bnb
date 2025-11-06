"""Helper utilities."""
from datetime import datetime
from typing import Dict, Any


def format_response(data: Any, message: str = None, status: str = 'success') -> Dict:
    """Format API response."""
    response = {
        'status': status,
        'data': data
    }
    
    if message:
        response['message'] = message
    
    return response


def format_error(message: str, code: str = None) -> Dict:
    """Format error response."""
    response = {
        'status': 'error',
        'message': message
    }
    
    if code:
        response['code'] = code
    
    return response


def parse_date(date_string: str) -> datetime:
    """Parse date string to datetime."""
    try:
        return datetime.fromisoformat(date_string.replace('Z', '+00:00'))
    except ValueError:
        raise ValueError(f"Invalid date format: {date_string}")

