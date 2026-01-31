# 🌍 AeroGuard

**Air Quality Forecasting & Health Risk Assessment System**

A hackathon project that combines advanced time-series forecasting, spatial interpolation, and explainable AI to provide actionable air quality insights for different user personas.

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
├── app.py                 # Main Streamlit application
├── data_gen.py           # Synthetic data generator
├── requirements.txt      # Python dependencies
├── data/                 # Generated data files
├── models/               # Trained ML models
├── utils/                # Utility functions
└── assets/               # Static assets (images, etc.)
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

**Stage 2: ML Models** 🔄 (Coming Next)
- [ ] Time-series forecasting
- [ ] Spatial interpolation
- [ ] Model explainability

**Stage 3: UI/UX** ⏳
- [ ] Interactive dashboards
- [ ] Heat maps
- [ ] Health risk assessment

---

## 👨‍💻 Development

Built for a high-stakes hackathon with focus on:
- **Technical Accuracy** - Robust forecasting & interpolation
- **Explainability** - Transparent AI decisions
- **Visual Excellence** - Modern, stunning dark-mode UI

---

## 📝 License

MIT License - Hackathon Project

---

**Built with ❤️ for AeroGuard Hackathon**
