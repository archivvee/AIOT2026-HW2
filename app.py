import streamlit as st
import pandas as pd
import folium
from streamlit_folium import st_folium
import os
import sqlite3
from fetch_weather import fetch_weather

# Page configuration
st.set_page_config(page_title="Taiwan 7-Day Weather Forecast", layout="wide")

st.title("🇹🇼 Taiwan 7-Day Weather Dashboard")

# Function to load data from SQLite
def load_data_from_db():
    if not os.path.exists("weather.db"):
        fetch_weather()
    
    conn = sqlite3.connect("weather.db")
    df = pd.read_sql_query("SELECT * FROM weather_forecast", conn)
    conn.close()
    return df

# Initialize data
df = load_data_from_db()

# Sidebar: Region Selector
st.sidebar.header("Filter Options")
available_regions = sorted(df["region"].unique())
selected_region = st.sidebar.selectbox("Select Region", available_regions)

# Sidebar: Date Selector (for Map view)
available_dates = sorted(df["date"].unique())
selected_date = st.sidebar.selectbox("Select Date (for Map View)", available_dates)

# Filter data: 7-day data for selected region
region_df = df[df["region"] == selected_region].sort_values("date")

# Filter data: Map data for selected date
map_df = df[df["date"] == selected_date]

# Layout: Main content
tab1, tab2 = st.tabs(["📊 Regional Trends", "🗺️ Taiwan Map"])

with tab1:
    st.header(f"7-Day Forecast for {selected_region}")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.subheader("Temperature Trend")
        # Prepare chart data
        chart_data = region_df.set_index("date")[["min_t", "max_t"]]
        st.line_chart(chart_data)
        
    with col2:
        st.subheader("Weekly Table")
        st.dataframe(region_df[["date", "min_t", "max_t", "avg_t"]], use_container_width=True, hide_index=True)

with tab2:
    st.header(f"Taiwan Temperature Map - {selected_date}")
    
    def get_color(temp):
        if temp < 20: return "blue"
        elif 20 <= temp < 25: return "green"
        elif 25 <= temp < 30: return "#FFD700"
        else: return "red"

    # Initialize Folium Map
    m = folium.Map(location=[23.7, 121.0], zoom_start=7)
    
    for _, row in map_df.iterrows():
        color = get_color(row["avg_t"])
        popup_text = f"<b>{row['region']}</b><br>Min: {row['min_t']}°C<br>Max: {row['max_t']}°C"
        
        folium.CircleMarker(
            location=[row["lat"], row["lon"]],
            radius=15,
            color=color,
            fill=True,
            fill_color=color,
            fill_opacity=0.7,
            popup=folium.Popup(popup_text, max_width=200)
        ).add_to(m)
        
    st_folium(m, width="100%", height=500)

# Sidebar Refresh Button
if st.sidebar.button("Refresh Data from API"):
    with st.spinner("Updating database..."):
        fetch_weather()
    st.success("Database updated!")
    st.rerun()

# Temperature Legend in Sidebar
st.sidebar.markdown("""
---
### 🌡️ Temperature Legend (Avg)
- 🔵 **Below 20°C**: Cold
- 🟢 **20°C - 25°C**: Mild
- 🟡 **25°C - 30°C**: Warm
- 🔴 **Above 30°C**: Hot
""")
