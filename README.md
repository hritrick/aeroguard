# 🌍 AeroGuard

**Air Quality Forecasting & Health Risk Assessment System**

An advanced AI-powered system that combines time-series forecasting, spatial interpolation, and explainable AI to provide actionable air quality insights for different user personas.

---

## 🎯 Project Overview

AeroGuard is an end-to-end system designed to:
- **Forecast** air quality levels using Prophet/XGBoost
- **Interpolate** spatial data using IDW for complete coverage
- **Explain** predictions using human-readable insights
- **Assess** health risks for different user personas
- **Visualize** data with interactive heatmaps and dashboards

---

## 👥 User Personas

1. **Children/Elderly** - High sensitivity to air pollutants
2. **Outdoor Workers/Athletes** - High exposure duration
3. **General Public** - Standard risk assessment

---

## 🛠️ Tech Stack

| Component | Technology |
|-----------|-----------|
| Language | Python 3.10+ |
| Frontend | Streamlit + Custom CSS |
| Data Processing | Pandas, NumPy |
| ML/Forecasting | Prophet, XGBoost |
| Explainability | Rule-based + SHAP |
| Spatial Analysis | IDW, Scipy |
| Visualization | Folium, Plotly |

---

## 📁 Project Structure

```
AeroGuard/
├── app.py                     # Main Streamlit application
├── data_gen.py               # Synthetic data generator
├── forecasting_engine.py     # Prophet-based ML engine
├── spatial_engine.py         # IDW spatial interpolation
├── requirements.txt          # Python dependencies
├── data/                     # Generated data files
│   └── air_quality_data.csv
├── models/                   # Trained ML models
│   └── prophet_pm25.pkl
├── utils/                    # Utility functions
│   └── aqi_utils.py         # AQI calculations
└── assets/                   # Static assets
```

---

## 🚀 Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Generate Synthetic Data

```bash
python data_gen.py
```

This will create 30 days of hourly air quality data for 8 sensor locations.

### 3. Run the Application

```bash
streamlit run app.py
```

### 4. Explore Features

**Data Overview Tab:**
- View raw sensor data
- Statistical summaries
- Sensor location details

**12-Hour Forecast Tab:**
- Click "Train Model" to train Prophet forecaster
- View interactive forecast chart with confidence intervals
- Read AI-generated explanations for each hour
- Check risk classifications

**Map View Tab:**
- Interactive heatmap with IDW spatial interpolation
- Adjust grid resolution (20-80)
- Toggle sensor markers
- WHO color-coded risk zones

---

## 📊 Data Features

The synthetic data generator creates realistic patterns including:

- **PM2.5 & PM10** - Particulate matter concentrations
- **Temperature** - Ambient temperature (°C)
- **Humidity** - Relative humidity (%)
- **Wind Speed** - Wind velocity (km/h)
- **Traffic Density** - Traffic intensity score (0-100)

**Realistic Patterns:**
- ✅ Rush hour pollution spikes (8-10 AM, 6-9 PM)
- ✅ Wind dispersion effects
- ✅ Weekend traffic reduction
- ✅ Location-specific baselines (Industrial vs Park)
- ✅ Diurnal temperature variations

---

## 📈 Current Status

**Stage 1: Data Foundation** ✅
- [x] Synthetic data generator
- [x] Project structure
- [x] Basic Streamlit app
- [x] Data verification

**Stage 2: ML Models & Forecasting** ✅
- [x] Prophet-based time-series forecasting
- [x] 12-hour ahead PM2.5 predictions
- [x] WHO-based risk classification
- [x] Human-readable explanations
- [x] Interactive Plotly visualizations

**Stage 3: Spatial Intelligence** ✅
- [x] IDW spatial interpolation
- [x] Folium heatmap visualization
- [x] Interactive Map View tab
- [x] WHO color-coded risk zones
- [x] Real-time grid generation

**Future Enhancements:** ⏳
- [ ] SHAP model explainability
- [ ] Kriging interpolation comparison
- [ ] Persona-based health advisories
- [ ] Historical playback animations

---

## 🔮 Forecasting Features

### Prophet Time-Series Model
- Automatic seasonality detection
- 95% confidence intervals
- Multi-variate regression (weather, traffic)
- Hourly predictions for next 12 hours

### Risk Classification
Based on WHO PM2.5 air quality standards:
- 🟢 **Good** (0-50 µg/m³)
- 🟡 **Moderate** (51-100 µg/m³)
- 🟠 **Unhealthy for Sensitive** (101-150 µg/m³)
- 🔴 **Unhealthy** (151-200 µg/m³)
- 🟣 **Very Unhealthy** (201-300 µg/m³)
- ⚫ **Hazardous** (300+ µg/m³)

### Explainability Engine
Provides human-readable insights such as:
> "Air quality is elevated due to peak morning traffic congestion combined with stagnant wind conditions limiting pollutant dispersion. Sensitive groups should limit outdoor exposure."

---

## 🗺️ Spatial Interpolation Features

### Inverse Distance Weighting (IDW)
- Interpolates pollution levels for unsampled areas
- Power parameter: 2 (distance-weighted averaging)
- Adjustable grid resolution (20x20 to 80x80)
- Coverage: City bounding box + 10% margin

### Interactive Heatmap
- **Base layer:** OpenStreetMap tiles
- **Overlay:** Color-coded PM2.5 interpolation
- **Markers:** Sensor locations with popup details
- **Legend:** WHO risk categories
- **Controls:** Zoom, pan, resolution slider

### Visualization
Green areas = Safe air quality  
Yellow areas = Moderate pollution  
Orange/Red areas = Unhealthy conditions  
Purple/Maroon areas = Hazardous levels

---

## 👨‍💻 Development

Built for **Hack-AI-thon** with focus on:
- **Technical Accuracy** - Robust forecasting & interpolation
- **Explainability** - Transparent AI decisions
- **Visual Excellence** - Modern, stunning dark-mode UI

---

## 📝 License

MIT License

---

**Built with ❤️ for Hack-AI-thon**
