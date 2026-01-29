def calculate_base_score(temp_low, temp_high):
    """Calculate base sap run score from temperature alone"""
    score = 0
    
    # Night temp scoring (0-50 points)
    if temp_low > 32:
        night_score = 0
    elif 24 <= temp_low <= 28:
        night_score = 50
    elif 20 <= temp_low < 24:
        night_score = 40 - (24 - temp_low) * 3
    elif 28 < temp_low <= 32:
        night_score = 50 - (temp_low - 28) * 8
    else:
        night_score = 20
    
    # Day temp scoring (0-50 points)
    if 40 <= temp_high <= 45:
        day_score = 50
    elif 35 <= temp_high < 40:
        day_score = 30 + (temp_high - 35) * 4
    elif 45 < temp_high <= 50:
        day_score = 50 - (temp_high - 45) * 6
    elif temp_high > 50:
        day_score = max(0, 20 - (temp_high - 50) * 2)
    else:
        day_score = 10
    
    return round(night_score + day_score)

def estimate_season_dates(latitude, elevation_feet):
    """
    Estimate sap season start/end based on latitude and elevation
    
    Calibrated to Northwest Maple Association data:
    - Western PA (41°N, 1200ft): Mid-Feb to Early April
    - Vermont (44°N, 500ft): Late Feb to Mid-April
    
    Base: 41°N, 1000ft = Feb 15 - April 5
    - Each degree north delays by ~4 days
    - Each 1000ft elevation delays by ~3 days
    """
    # Base season at 41°N, 1000ft (Western PA reference)
    base_lat = 41.0
    base_elevation = 1000
    base_start_day = 46   # Feb 15 (day of year)
    base_end_day = 95     # April 5
    
    # Latitude adjustment: ~4 days per degree north
    lat_offset = (latitude - base_lat) * 4
    
    # Elevation adjustment: ~3 days per 1000 feet
    elevation_offset = (elevation_feet - base_elevation) / 1000 * 3
    
    # Calculate season window
    season_start = base_start_day + lat_offset + elevation_offset
    season_end = base_end_day + lat_offset + elevation_offset
    
    return int(season_start), int(season_end)

def get_season_multiplier(date, latitude, elevation_feet):
    """
    Apply penalty based on how far from estimated season
    Gradual step-down by week outside typical season
    """
    day_of_year = date.timetuple().tm_yday
    
    season_start, season_end = estimate_season_dates(latitude, elevation_feet)
    
    # In peak season - no penalty
    if season_start <= day_of_year <= season_end:
        return 1.0
    
    # Calculate weeks outside season
    if day_of_year < season_start:
        weeks_out = (season_start - day_of_year) / 7
    else:
        weeks_out = (day_of_year - season_end) / 7
    
    # Step down by week
    if weeks_out <= 2:
        return 0.7   # Within 2 weeks of season
    elif weeks_out <= 4:
        return 0.4   # Within 4 weeks of season
    else:
        return 0.1   # Way outside season

def calculate_final_score(base_score, streak_days, days_since_last_run, date=None, latitude=None, elevation_feet=0):
    """Apply streak, recovery, and season multipliers to base score"""
    if streak_days == 0:
        streak_multiplier = 1.0
    elif streak_days == 1:
        streak_multiplier = 1.05
    elif streak_days == 2:
        streak_multiplier = 1.15
    elif streak_days == 3:
        streak_multiplier = 1.25
    else:
        streak_multiplier = 1.3
    
    if days_since_last_run >= 3:
        recovery_bonus = 1.1
    elif days_since_last_run >= 2:
        recovery_bonus = 1.05
    else:
        recovery_bonus = 1.0
    
    if streak_days > 7:
        fatigue_penalty = 0.9
    else:
        fatigue_penalty = 1.0
    
    final = base_score * streak_multiplier * recovery_bonus * fatigue_penalty
    
    # Apply season multiplier if we have location data
    if date and latitude:
        from datetime import datetime
        if isinstance(date, str):
            date = datetime.strptime(date, '%Y-%m-%d').date()
        season_mult = get_season_multiplier(date, latitude, elevation_feet)
        final = final * season_mult
    
    return min(100, round(final))

def get_recommendation(score):
    """Simple yes/no recommendation"""
    if score >= 60:
        return "✅ YES - Check buckets today", "success"
    elif score >= 40:
        return "⚡ MAYBE - Light flow possible", "warning"
    else:
        return "❌ NO - Skip it", "error"
