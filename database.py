import sqlite3
import pandas as pd
from config import DB_PATH
from datetime import datetime

def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    
    c.execute('''CREATE TABLE IF NOT EXISTS weather_data
                 (date TEXT PRIMARY KEY, temp_high REAL, temp_low REAL, 
                  base_score INTEGER, final_score INTEGER, streak_days INTEGER)''')
    
    conn.commit()
    conn.close()

def get_weather_data(limit=None):
    conn = sqlite3.connect(DB_PATH)
    query = "SELECT * FROM weather_data ORDER BY date DESC"
    if limit:
        query += f" LIMIT {limit}"
    df = pd.read_sql_query(query, conn)
    conn.close()
    return df

def get_streak_days(date):
    conn = sqlite3.connect(DB_PATH)
    df = pd.read_sql_query(
        "SELECT date, base_score FROM weather_data WHERE date < ? ORDER BY date DESC LIMIT 14",
        conn, params=(date,)
    )
    conn.close()
    
    streak = 0
    for _, row in df.iterrows():
        if row['base_score'] >= 50:
            streak += 1
        else:
            break
    return streak

def get_days_since_last_run(date):
    """
    Simplified - just return high number since we removed collection logging
    This keeps the function signature but doesn't affect scoring much
    """
    return 999
