import requests
import pandas as pd
import os
from dotenv import load_dotenv
import json
from datetime import datetime
import sqlite3

# Load environment variables
load_dotenv()

API_KEY = os.getenv("CWA_API_KEY", "YOUR_API_KEY_HERE")
BASE_URL = "https://opendata.cwa.gov.tw/api/v1/rest/datastore/F-A0010-001"

REGION_COORDS = {
    "北部地區": [25.04, 121.51],
    "中部地區": [24.14, 120.67],
    "南部地區": [22.62, 120.30],
    "東北部地區": [24.75, 121.75],
    "東部地區": [23.97, 121.60],
    "東南部地區": [22.75, 121.11]
}

def init_db():
    conn = sqlite3.connect("weather.db")
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS weather_forecast (
            region TEXT,
            date TEXT,
            min_t REAL,
            max_t REAL,
            avg_t REAL,
            lat REAL,
            lon REAL,
            PRIMARY KEY (region, date)
        )
    """)
    conn.commit()
    conn.close()

def save_to_db(df):
    init_db()
    conn = sqlite3.connect("weather.db")
    # Use if_exists="replace" to ensure the latest data is present
    df.to_sql("weather_forecast", conn, if_exists="replace", index=False)
    conn.close()

def fetch_weather():
    if API_KEY == "YOUR_API_KEY_HERE":
        print("Warning: API Key not set. Using sample data for demonstration.")
        df = generate_mock_data()
        save_to_db(df)
        return df

    params = {
        "Authorization": API_KEY,
        "format": "JSON"
    }

    try:
        # Handle SSL verification issues as requested
        response = requests.get(BASE_URL, params=params, verify=False)
        response.raise_for_status()
        data = response.json()
        
        locations = data.get("records", {}).get("location", [])
        weather_list = []

        for loc in locations:
            region_name = loc.get("locationName")
            if region_name not in REGION_COORDS:
                continue

            elements = loc.get("weatherElement", [])
            max_t = None
            min_t = None
            
            for element in elements:
                element_name = element.get("elementName")
                if element_name in ["MaxT", "最高氣溫"]:
                    max_t = element.get("time", [])
                elif element_name in ["MinT", "最低氣溫"]:
                    min_t = element.get("time", [])

            if max_t and min_t:
                for i in range(len(max_t)):
                    start_time = max_t[i].get("startTime")
                    date_str = start_time.split(" ")[0]
                    
                    max_val = max_t[i].get("parameter", {}).get("parameterValue")
                    min_val = min_t[i].get("parameter", {}).get("parameterValue")
                    
                    weather_list.append({
                        "region": region_name,
                        "date": date_str,
                        "min_t": float(min_val),
                        "max_t": float(max_val),
                        "avg_t": (float(min_val) + float(max_val)) / 2,
                        "lat": REGION_COORDS[region_name][0],
                        "lon": REGION_COORDS[region_name][1]
                    })

        df = pd.DataFrame(weather_list)
        save_to_db(df)
        print("Data successfully saved to weather.db")
        return df

    except Exception as e:
        print(f"Error fetching data: {e}")
        df = generate_mock_data()
        save_to_db(df)
        return df

def generate_mock_data():
    dates = pd.date_range(start=datetime.now(), periods=7).strftime("%Y-%m-%d").tolist()
    mock_list = []
    import random
    for region, coords in REGION_COORDS.items():
        for date in dates:
            min_t = random.uniform(15, 25)
            max_t = min_t + random.uniform(5, 10)
            mock_list.append({
                "region": region,
                "date": date,
                "min_t": round(min_t, 1),
                "max_t": round(max_t, 1),
                "avg_t": round((min_t + max_t) / 2, 1),
                "lat": coords[0],
                "lon": coords[1]
            })
    return pd.DataFrame(mock_list)

if __name__ == "__main__":
    fetch_weather()
