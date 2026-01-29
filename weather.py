import requests
from datetime import datetime, timedelta
from config import get_location

def fetch_weather_forecast():
    """
    Get 7-day forecast from Open-Meteo (free, no API key required)
    Returns: (daily_temps dict, elevation in feet)
    """
    lat, lon = get_location()
    
    # Open-Meteo API endpoint
    url = "https://api.open-meteo.com/v1/forecast"
    
    params = {
        'latitude': lat,
        'longitude': lon,
        'daily': 'temperature_2m_max,temperature_2m_min',
        'temperature_unit': 'fahrenheit',
        'timezone': 'America/New_York',
        'forecast_days': 7
    }
    
    try:
        response = requests.get(url, params=params)
        data = response.json()
        
        # Extract elevation (returned in meters, convert to feet)
        elevation_meters = data.get('elevation', 0)
        elevation_feet = elevation_meters * 3.28084
        
        # Parse daily forecast
        daily_temps = {}
        dates = data['daily']['time']
        highs = data['daily']['temperature_2m_max']
        lows = data['daily']['temperature_2m_min']
        
        for i, date_str in enumerate(dates):
            date = datetime.strptime(date_str, '%Y-%m-%d').date()
            daily_temps[date] = {
                'high': highs[i],
                'low': lows[i]
            }
        
        return daily_temps, elevation_feet
        
    except Exception as e:
        print(f"Weather fetch error: {e}")
        return {}, 0
