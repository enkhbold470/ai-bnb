"""Tests for utility functions."""
import pytest
from datetime import datetime
from app.utils import format_response, format_error, parse_date


class TestFormatResponse:
    """Test format_response utility."""
    
    def test_format_response_with_data(self):
        """Test formatting response with data."""
        result = format_response({'key': 'value'})
        
        assert result['status'] == 'success'
        assert result['data'] == {'key': 'value'}
    
    def test_format_response_with_message(self):
        """Test formatting response with message."""
        result = format_response({'key': 'value'}, message='Operation successful')
        
        assert result['status'] == 'success'
        assert result['data'] == {'key': 'value'}
        assert result['message'] == 'Operation successful'
    
    def test_format_response_with_status(self):
        """Test formatting response with custom status."""
        result = format_response({'key': 'value'}, status='pending')
        
        assert result['status'] == 'pending'


class TestFormatError:
    """Test format_error utility."""
    
    def test_format_error_basic(self):
        """Test formatting basic error."""
        result = format_error('Something went wrong')
        
        assert result['status'] == 'error'
        assert result['message'] == 'Something went wrong'
    
    def test_format_error_with_code(self):
        """Test formatting error with code."""
        result = format_error('Not found', code='NOT_FOUND')
        
        assert result['status'] == 'error'
        assert result['message'] == 'Not found'
        assert result['code'] == 'NOT_FOUND'


class TestParseDate:
    """Test parse_date utility."""
    
    def test_parse_date_iso_format(self):
        """Test parsing ISO format date."""
        date_str = '2025-11-06T14:30:00+00:00'
        result = parse_date(date_str)
        
        assert isinstance(result, datetime)
        assert result.year == 2025
        assert result.month == 11
        assert result.day == 6
    
    def test_parse_date_iso_with_z(self):
        """Test parsing ISO format date with Z."""
        date_str = '2025-11-06T14:30:00Z'
        result = parse_date(date_str)
        
        assert isinstance(result, datetime)
    
    def test_parse_date_invalid_format(self):
        """Test parsing invalid date format."""
        with pytest.raises(ValueError):
            parse_date('invalid-date')

