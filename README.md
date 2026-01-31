# AeroGuard Enterprise

Production-grade air quality forecasting and spatial interpolation platform. Real-time PM2.5 prediction with WHO-compliant risk assessment.

## Architecture

**Frontend**: Streamlit dark mode SaaS dashboard  
**Backend**: Prophet time-series forecasting, IDW spatial interpolation  
**Data Layer**: Synthetic sensor network simulation (8 nodes, 30-day historical)  
**Storage**: Pickle model persistence, CSV data storage

### System Components

```
├── app.py                    # Main Streamlit application (sidebar navigation)
├── forecasting_engine.py     # Prophet forecasting & explainability
├── spatial_engine.py         # IDW interpolation & Folium heatmaps
├── data_gen.py               # Synthetic data generation
└── utils/
    └── aqi_utils.py          # WHO AQI calculations & risk classification
```

---

## Installation

### Prerequisites
- Python 3.9+
- pip

### Setup

```bash
# Clone repository
git clone <repository-url>
cd AeroGuard

# Install dependencies
pip3 install -r requirements.txt

# Generate synthetic data
python3 data_gen.py

# Launch application
python3 -m streamlit run app.py
```

**Access**: http://localhost:8501

---

## Forecasting Methodology

### Ensemble Hybrid Approach

**Primary Model**: Facebook Prophet  
- Multi-variate regression (temperature, humidity, wind speed, traffic density)
- Automatic seasonality detection (daily, weekly patterns)
- 95% confidence intervals

**Spatial Coverage**: Inverse Distance Weighting (IDW)  
- Haversine distance calculation for geographic accuracy
- Configurable grid resolution (20x20 to 80x80)
- Real-time interpolation (<1s for 50x50 grid)

**Risk Classification**: WHO Air Quality Guidelines 2021  
- 6-tier system (Good → Hazardous)
- Dynamic AQI calculation
- Health impact explanations

---

## Local Deployment

### Quick Start

```bash
# 1. Install dependencies
pip3 install -r requirements.txt

# 2. Generate data (creates data/air_quality_data.csv)
python3 data_gen.py

# 3. Run application
python3 -m streamlit run app.py
```

### Production Configuration

```bash
# Hide Streamlit branding (already configured in app.py)
# CSS injection: #MainMenu, footer, header {visibility: hidden;}

# For external access
streamlit run app.py --server.address 0.0.0.0 --server.port 8501
```

### Navigation

- **Dashboard**: System overview, Fresh Air Timer, current sensor readings
- **Analytics**: 12-hour forecast with historical context and confidence intervals
- **Geospatial**: Interactive heatmap with adjustable grid resolution
- **Settings**: Model information and system configuration

---

## Features

✅ Sidebar navigation (streamlit-option-menu)  
✅ Custom Fresh Air Timer with pulsing status indicators  
✅ Dark mode SaaS aesthetic (#0e1117 background)  
✅ Hidden Streamlit branding for standalone app feel  
✅ Prophet-based multi-variate forecasting  
✅ IDW spatial interpolation with Folium visualization  
✅ WHO-compliant risk classification  
✅ Real-time model training capability  

---

## Data Schema

**Sensor Data**:
```
timestamp, sensor_id, location_name, location_type, latitude, longitude,
pm25, pm10, temperature, humidity, wind_speed, wind_direction, traffic_density
```

**Forecast Output**:
```
ds (timestamp), pm25_predicted, pm25_lower, pm25_upper, aqi, risk_category
```

---

## Technology Stack

**Core**:
- Streamlit 1.31+ (UI framework)
- Prophet 1.1+ (forecasting)
- Scipy 1.11+ (spatial interpolation)
- Folium 0.15+ (interactive maps)

**Visualization**:
- Plotly 5.18+ (charts)
- streamlit-folium 0.15+ (map integration)
- streamlit-option-menu 0.3+ (navigation)

**ML/Data**:
- pandas 2.0+ (data manipulation)
- numpy 1.24+ (numerical operations)
- scikit-learn 1.3+ (preprocessing)

---

## License

MIT License

---

<sub>Built with ❤️ for Hack-AI-thon</sub>
