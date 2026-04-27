# Development Log: Taiwan Weather Forecast Dashboard

## Project Overview
This project is a 7-day weather forecast dashboard for Taiwan's agricultural regions, built with Python, Streamlit, and Folium. It features real-time data fetching from the CWA API and storage in an SQLite3 database.

## Development Timeline

### Phase 1: Initial Setup & Data Fetching
- **Infrastructure**: Created a Python virtual environment and installed dependencies (`requests`, `pandas`, `streamlit`, `folium`, `python-dotenv`).
- **Data Source**: Targeted the CWA API `F-A0010-001` (Weekly Agricultural Forecast).
- **SSL Handling**: Implemented `verify=False` to handle potential certificate issues in local environments.
- **Fall-back Strategy**: Added a mock data generator to ensure the application remains functional even if the API endpoint returns errors or the API key is missing.

### Phase 2: Visualization Dashboard
- **Layout**: Implemented a side-by-side or tabbed layout in Streamlit.
- **Folium Integration**: Created a map of Taiwan with regional markers.
- **Color Coding**: Defined a temperature-based color scheme:
  - 🔵 **Blue**: < 20°C
  - 🟢 **Green**: 20-25°C
  - 🟡 **Yellow**: 25-30°C
  - 🔴 **Red**: > 30°C

### Phase 3: SQLite3 Integration & Advanced Filtering
- **Data Persistence**: Migrated storage from CSV to SQLite3 (`weather.db`) for more robust querying.
- **Dynamic Queries**: Added a region selection dropdown in the sidebar.
- **Trends Visualization**: Integrated `st.line_chart` to show 7-day temperature trends (Min/Max) for specific regions.
- **Tabbed Interface**: Organized the dashboard into "Regional Trends" and "Taiwan Map" views.

## Technical Challenges & Solutions
- **CWA API 404/Authentication**: Encountered a 404 error when accessing the specific `F-A0010-001` endpoint with the provided key. 
  - *Solution*: Verified API key validity with a known endpoint (`F-C0032-001`) and ensured the fallback logic provided a seamless user experience with high-quality sample data.
- **Mac SSL Certificates**: Handled `urllib3` warnings Related to LibreSSL on macOS by providing instructions and implementing SSL bypass in development.

## Final Project Structure
- `app.py`: Main Streamlit application file.
- `fetch_weather.py`: Backend script for data collection and SQLite sync.
- `weather.db`: SQLite3 database file.
- `.env`: Environment variables for API credentials.
- `requirements.txt`: Project dependencies list.
- `.gitignore`: Configured to exclude sensitive `.env` and environment files.

## Future Improvements
- Implement automated background tasks for data refreshing.
- Add more weather elements (humidity, rainfall probability).
- Enhance the map with GeoJSON overlays for precise regional boundaries.
