# 🌍 AeroGuard

**Air Quality Forecasting & Health Risk Assessment System**

An advanced AI-powered system that combines time-series forecasting, spatial interpolation, and explainable AI to provide actionable air quality insights for different user personas.

---

## 🎯 Project Overview

AeroGuard is an end-to-end system designed to:
- **Forecast** air quality levels using Prophet/XGBoost
- **Interpolate** spatial data using Kriging for complete coverage
- **Explain** predictions using SHAP for transparency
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
| Explainability | SHAP |
| Spatial Analysis | PyKrige, Scipy |
| Visualization | Folium, Plotly |

---

## 📁 Project Structure

```
AeroGuard/
├── app.py                     # Main Streamlit application
├── data_gen.py               # Synthetic data generator
├── forecasting_engine.py     # Prophet-based ML engine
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

### 4. Train Forecasting Model

- Navigate to the **"12-Hour Forecast"** tab
- Click **"Train Model"** button
- Wait for Prophet model training to complete (~30 seconds)

### 5. View Forecasts

- Explore the interactive 12-hour PM2.5 forecast chart
- Read human-readable explanations for each forecast hour
- Check risk classifications and health advisories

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
- [ ] Spatial interpolation (Kriging)
- [ ] SHAP model explainability

**Stage 3: UI/UX** ⏳
- [ ] Interactive heatmaps
- [ ] Persona-based health advisories
- [ ] Geospatial visualization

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
