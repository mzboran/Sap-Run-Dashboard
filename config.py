import streamlit as st
import requests

DB_PATH = "sap_data.db"

# Western PA location (zip 16262) - actual coordinates from geocoding
DEFAULT_LAT = 40.8388
DEFAULT_LON = -79.6323

def get_location():
    """Get latitude and longitude from session state"""
    lat = st.session_state.get('lat', DEFAULT_LAT)
    lon = st.session_state.get('lon', DEFAULT_LON)
    return lat, lon

def lookup_zip_code(zip_code):
    """
    Convert US zip code to lat/long using free Nominatim API
    Returns: (lat, lon) or (None, None) if not found
    """
    try:
        url = f"https://nominatim.openstreetmap.org/search"
        params = {
            'postalcode': zip_code,
            'country': 'us',
            'format': 'json',
            'limit': 1
        }
        headers = {
            'User-Agent': 'SapRunForecast/1.0'  # Required by Nominatim
        }
        
        response = requests.get(url, params=params, headers=headers)
        data = response.json()
        
        if data and len(data) > 0:
            lat = float(data[0]['lat'])
            lon = float(data[0]['lon'])
            return lat, lon
        
        return None, None
        
    except Exception as e:
        print(f"Zip code lookup error: {e}")
        return None, None
