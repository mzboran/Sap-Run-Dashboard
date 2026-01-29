import streamlit as st
from config import get_location, lookup_zip_code
from database import init_db
from datetime import datetime, timedelta
import pandas as pd
from weather import fetch_weather_forecast
from scoring import calculate_base_score, calculate_final_score, get_recommendation, estimate_season_dates
from database import get_streak_days, get_days_since_last_run

def main():
    st.set_page_config(
        page_title="🍁 Sap Run Forecast",
        layout="wide",
        initial_sidebar_state="auto"
    )
    
    # Custom CSS to reduce padding and spacing
    st.markdown("""
        <style>
        /* Reduce padding around main content */
        .block-container {
            padding-top: 1.5rem;
            padding-bottom: 0rem;
        }
        
        /* Reduce space around headers */
        h1, h2, h3 {
            margin-top: 0rem;
            margin-bottom: 0.5rem;
        }
        
        /* Tighten metric spacing */
        [data-testid="stMetricValue"] {
            font-size: 1.8rem;
        }
        
        /* Reduce divider margins */
        hr {
            margin-top: 0.5rem;
            margin-bottom: 0.5rem;
        }
        </style>
    """, unsafe_allow_html=True)
    
    init_db()
    
    # Settings in sidebar
    with st.sidebar:
        st.header("⚙️ Settings")
        
        # Zip code lookup
        zip_code = st.text_input("US Zip Code", value="16262", max_chars=5)
        if st.button("Look Up Location", use_container_width=True):
            lat, lon = lookup_zip_code(zip_code)
            if lat and lon:
                st.session_state['lat'] = lat
                st.session_state['lon'] = lon
                st.success(f"Location updated!")
                st.rerun()
            else:
                st.error("Zip code not found")
        
        st.divider()
        
        # Manual override
        st.subheader("Manual Coordinates")
        st.number_input("Latitude", value=st.session_state.get('lat', 40.8388), key="lat", format="%.4f")
        st.number_input("Longitude", value=st.session_state.get('lon', -79.6323), key="lon", format="%.4f")
    
    # Simple header
    st.title("🍁 Sap Run Forecast")
    
    st.divider()
    
    # Fetch weather data
    weather, elevation = fetch_weather_forecast()
    lat, lon = get_location()
    
    if not weather:
        st.error("Unable to fetch weather data. Check your location settings.")
        return
    
    # Get today's date
    today = datetime.now().date()
    today_str = today.strftime('%Y-%m-%d')
    
    # ========== TODAY'S FORECAST (BIG) ==========
    st.subheader("📅 Today's Forecast")
    
    if today in weather:
        temp_high = weather[today]['high']
        temp_low = weather[today]['low']
        
        base_score = calculate_base_score(temp_low, temp_high)
        streak = get_streak_days(today_str)
        days_since = get_days_since_last_run(today_str)
        final_score = calculate_final_score(base_score, streak, days_since, today, lat, elevation)
        
        recommendation, alert_type = get_recommendation(final_score)
        
        # Big prominent decision
        if alert_type == "success":
            st.success(f"# {recommendation}")
        elif alert_type == "warning":
            st.warning(f"# {recommendation}")
        else:
            st.error(f"# {recommendation}")
        
        # Today's details
        col1, col2, col3, col4 = st.columns(4)
        col1.metric("High", f"{temp_high:.0f}°F")
        col2.metric("Low", f"{temp_low:.0f}°F")
        col3.metric("Score", final_score)
        col4.metric("Elevation", f"{elevation:.0f} ft")
        
        # Contextual info
        if streak > 0:
            st.info(f"🔥 Day {streak + 1} of good conditions - trees building pressure!")
        
        # Season info
        season_start, season_end = estimate_season_dates(lat, elevation)
        start_date = datetime(today.year, 1, 1) + timedelta(days=season_start - 1)
        end_date = datetime(today.year, 1, 1) + timedelta(days=season_end - 1)
        
        st.caption(f"📅 Estimated season for your location: {start_date.strftime('%b %d')} - {end_date.strftime('%b %d')}")
    
    st.divider()
    
    # ========== 7-DAY OUTLOOK ==========
    st.subheader("📊 7-Day Outlook")
    
    forecast_data = []
    for i in range(7):
        date = datetime.now().date() + timedelta(days=i)
        if date in weather:
            temp_high = weather[date]['high']
            temp_low = weather[date]['low']
            base_score = calculate_base_score(temp_low, temp_high)
            
            date_str = date.strftime('%Y-%m-%d')
            streak = get_streak_days(date_str)
            days_since = get_days_since_last_run(date_str)
            
            final_score = calculate_final_score(base_score, streak, days_since, date, lat, elevation)
            recommendation, _ = get_recommendation(final_score)
            
            forecast_data.append({
                'Date': date.strftime('%a %m/%d'),
                'High': f"{temp_high:.0f}°F",
                'Low': f"{temp_low:.0f}°F",
                'Score': final_score,
                'Check Buckets?': recommendation
            })
    
    if forecast_data:
        df = pd.DataFrame(forecast_data)
        
        # Summary metric
        check_days = sum(1 for row in forecast_data if '✅' in row['Check Buckets?'])
        st.metric("Days worth checking this week", f"{check_days} out of 7")
        
        # Table
        st.dataframe(
            df,
            hide_index=True,
            use_container_width=True,
            column_config={
                "Score": st.column_config.ProgressColumn(
                    "Score",
                    help="Sap run score (0-100)",
                    min_value=0,
                    max_value=100,
                )
            }
        )

if __name__ == "__main__":
    main()

