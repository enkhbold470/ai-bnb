"""AI service using Dedalus Labs."""
import os
import asyncio
import re
from typing import Optional, Dict, List
from datetime import datetime
from app.config import Config


def parse_natural_language_query(query: str) -> Dict:
    """Parse natural language query into structured search parameters."""
    params = {}
    lower_query = query.lower()
    
    cities_map = {
        'sf': 'San Francisco',
        'san francisco': 'San Francisco',
        'nyc': 'New York',
        'new york': 'New York',
        'la': 'Los Angeles',
        'los angeles': 'Los Angeles',
        'chicago': 'Chicago',
        'miami': 'Miami',
        'seattle': 'Seattle',
        'boston': 'Boston',
        'paris': 'Paris',
        'london': 'London',
        'tokyo': 'Tokyo'
    }
    
    # Try direct city name matching first (before regex patterns)
    for city_key, city_name in cities_map.items():
        if city_key in lower_query:
            params['city'] = city_name
            break
    
    # Extract city/location using regex patterns (only if not found above)
    if 'city' not in params:
        city_patterns = [
            r'\b(in|at|near|around|to)\s+([A-Z][a-zA-Z\s]+?)(?:\s+from|\s+on|\s+for|\s+from|\s+to|$)',
            r'\b([A-Z][a-zA-Z\s]+?)(?:\s+from|\s+on|\s+for)',
        ]
        
        for pattern in city_patterns:
            match = re.search(pattern, query, re.IGNORECASE)
            if match:
                city = match.group(2 if len(match.groups()) > 1 else 1).strip()
                params['city'] = cities_map.get(city.lower(), city)
                break
    
    # Extract dates
    date_patterns = [
        (r'(\d{1,2})/(\d{1,2})/(\d{4})', '%m/%d/%Y'),  # MM/DD/YYYY
        (r'(\d{4})-(\d{1,2})-(\d{1,2})', '%Y-%m-%d'),  # YYYY-MM-DD
    ]
    
    dates_found = []
    for pattern, date_format in date_patterns:
        matches = re.finditer(pattern, query)
        for match in matches:
            try:
                date_str = match.group(0)
                # Try to parse and normalize to ISO format
                try:
                    parsed_date = datetime.strptime(date_str, date_format)
                    dates_found.append(parsed_date.strftime('%Y-%m-%d'))
                except ValueError:
                    dates_found.append(date_str)
            except:
                pass
    
    # Also try month name patterns
    month_pattern = r'(november|december|january|february|march|april|may|june|july|august|september|october)\s+(\d{1,2})(?:st|nd|rd|th)?'
    month_matches = re.finditer(month_pattern, query, re.IGNORECASE)
    for match in month_matches:
        month_name = match.group(1).lower()
        day = match.group(2)
        # Convert to date format (assuming current year)
        month_num = {
            'january': '01', 'february': '02', 'march': '03', 'april': '04',
            'may': '05', 'june': '06', 'july': '07', 'august': '08',
            'september': '09', 'october': '10', 'november': '11', 'december': '12'
        }.get(month_name, '01')
        dates_found.append(f"2025-{month_num}-{day.zfill(2)}")
    
    if len(dates_found) >= 2:
        params['check_in'] = dates_found[0]
        params['check_out'] = dates_found[1]
    elif len(dates_found) == 1:
        params['check_in'] = dates_found[0]
    
    # Extract guests
    guest_patterns = [
        r'\b(\d+)\s*(?:guest|guests|people|person|traveler|travelers)\b',
        r'\bfor\s+(\d+)\b',
    ]
    
    for pattern in guest_patterns:
        match = re.search(pattern, query, re.IGNORECASE)
        if match:
            params['guests'] = int(match.group(1))
            break
    
    if 'guests' not in params:
        params['guests'] = 1
    
    # Extract preferences/keywords
    preferences = []
    preference_keywords = {
        'parking': 'parking',
        'wifi': 'WiFi',
        'kitchen': 'Kitchen',
        'pool': 'Pool',
        'beach': 'Beach Access',
        'downtown': 'downtown',
        'cozy': 'cozy',
        'luxury': 'luxury',
        'pet': 'Pet Friendly'
    }
    
    for keyword, preference in preference_keywords.items():
        if keyword in lower_query:
            preferences.append(preference)
    
    if preferences:
        params['preferences'] = preferences
    
    return params


async def get_ai_recommendations(
    destination: str,
    check_in: str,
    check_out: str,
    guests: int,
    preferences: Optional[Dict] = None
) -> Dict:
    """Get AI-powered travel recommendations using Dedalus Labs."""
    try:
        from dedalus_labs import AsyncDedalus, DedalusRunner
        from dotenv import load_dotenv
        
        load_dotenv()
        
        api_key = os.environ.get('DEDALUS_API_KEY')
        if not api_key:
            return {'error': 'DEDALUS_API_KEY not configured'}
        
        client = AsyncDedalus()
        runner = DedalusRunner(client)
        
        prompt = f"""I'm planning a trip to {destination} from {check_in} to {check_out} for {guests} guests.
        Please provide:
        1. Property recommendations with descriptions
        2. Local attractions and activities
        3. Restaurant recommendations
        4. Travel tips and insights
        
        Preferences: {preferences or 'None specified'}
        """
        
        result = await runner.run(
            input=prompt,
            model="openai/gpt-4.1",
            mcp_servers=["windsor/brave-search-mcp"]
        )
        
        return {
            'recommendations': result.final_output,
            'success': True
        }
    
    except ImportError:
        return {'error': 'Dedalus Labs SDK not installed'}
    except Exception as e:
        return {'error': str(e)}


def get_ai_recommendations_sync(destination: str, check_in: str, check_out: str, guests: int, preferences: Optional[Dict] = None) -> Dict:
    """Synchronous wrapper for AI recommendations."""
    try:
        loop = asyncio.get_event_loop()
    except RuntimeError:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
    
    return loop.run_until_complete(
        get_ai_recommendations(destination, check_in, check_out, guests, preferences)
    )


async def generate_property_description(title: str, property_type: str, amenities: List[str], location: str) -> str:
    """Generate AI-powered property description."""
    try:
        from dedalus_labs import AsyncDedalus, DedalusRunner
        from dotenv import load_dotenv
        
        load_dotenv()
        
        api_key = os.environ.get('DEDALUS_API_KEY')
        if not api_key:
            return f"Beautiful {property_type} in {location}"
        
        client = AsyncDedalus()
        runner = DedalusRunner(client)
        
        prompt = f"""Write an engaging property description for:
        Title: {title}
        Type: {property_type}
        Location: {location}
        Amenities: {', '.join(amenities)}
        
        Make it compelling and highlight key features."""
        
        result = await runner.run(
            input=prompt,
            model="anthropic/claude-sonnet-4-20250514"
        )
        
        return result.final_output
    
    except Exception:
        return f"Beautiful {property_type} in {location}"

