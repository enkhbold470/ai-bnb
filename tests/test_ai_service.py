"""Tests for AI service."""
import pytest
from unittest.mock import patch, MagicMock
from app.services.ai_service import parse_natural_language_query


class TestParseNaturalLanguageQuery:
    """Test natural language query parsing."""
    
    def test_parse_city_sf(self):
        """Test parsing SF as city."""
        query = "I want to stay in SF from 11/11/2025 to 11/26/2025 for 1 guest"
        result = parse_natural_language_query(query)
        
        assert result['city'] == 'San Francisco'
        assert result['guests'] == 1
    
    def test_parse_city_new_york(self):
        """Test parsing New York as city."""
        query = "Looking for a place in New York from 12/01/2025 to 12/10/2025 for 2 guests"
        result = parse_natural_language_query(query)
        
        assert result['city'] == 'New York'
        assert result['guests'] == 2
    
    def test_parse_dates_mmddyyyy(self):
        """Test parsing dates in MM/DD/YYYY format."""
        query = "I want to stay in SF from 11/11/2025 to 11/26/2025"
        result = parse_natural_language_query(query)
        
        assert 'check_in' in result
        assert 'check_out' in result
        assert result['check_in'] == '11/11/2025'
        assert result['check_out'] == '11/26/2025'
    
    def test_parse_dates_month_name(self):
        """Test parsing dates with month names."""
        query = "I want to stay in San Francisco from November 11th to November 26th"
        result = parse_natural_language_query(query)
        
        assert 'check_in' in result
        assert 'check_out' in result
    
    def test_parse_guests(self):
        """Test parsing number of guests."""
        query = "I need accommodation for 4 guests in Paris"
        result = parse_natural_language_query(query)
        
        assert result['guests'] == 4
    
    def test_parse_preferences(self):
        """Test parsing preferences/keywords."""
        query = "I want a place with parking and WiFi in SF"
        result = parse_natural_language_query(query)
        
        assert 'preferences' in result
        assert 'parking' in result['preferences'] or 'WiFi' in result['preferences']
    
    def test_parse_default_guests(self):
        """Test default guests when not specified."""
        query = "I want to stay in SF"
        result = parse_natural_language_query(query)
        
        assert result['guests'] == 1
    
    def test_parse_complex_query(self):
        """Test parsing complex query."""
        query = "I'm looking for a cozy apartment in San Francisco from November 11th to November 26th for 2 guests. I prefer something near downtown with parking."
        result = parse_natural_language_query(query)
        
        assert result['city'] == 'San Francisco'
        assert result['guests'] == 2
        assert 'check_in' in result
        assert 'check_out' in result

