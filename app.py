"""
AeroGuard Enterprise - Air Quality Forecasting System

Production-grade air quality monitoring and prediction platform with spatial
interpolation, time-series forecasting, and risk assessment capabilities.

Features:
    - Real-time sensor data visualization
    - Prophet-based 12-hour PM2.5 forecasting
    - IDW spatial interpolation with interactive heatmaps
    - WHO-compliant risk classification

Dependencies:
    - streamlit: Web application framework
    - prophet: Time-series forecasting
    - folium: Interactive mapping
    - scipy: Spatial interpolation
"""

import streamlit as st
import pandas as pd
import os

# Import modules
from streamlit_folium import folium_static
from spatial_engine import HeatmapGenerator
from utils.aqi_utils import get_risk_category, get_risk_emoji

# Page configuration
st.set_page_config(
    page_title="AeroGuard Enterprise",
    page_icon="AG",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for modern dark mode
st.markdown("""
<style>
    /* Import modern font */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;600;700&display=swap');
    
    /* Global styling */
    * {
        font-family: 'Inter', sans-serif;
    }
    
    /* Main container */
    .main {
        background: linear-gradient(135deg, #0a0e27 0%, #1a1a2e 100%);
        color: #e0e0e0;
    }
    
    /* Headers */
    h1, h2, h3 {
        color: #ffffff;
        font-weight: 700;
    }
    
    h1 {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
    }
    
    /* Cards/containers */
    .stDataFrame {
        background: rgba(255, 255, 255, 0.05);
        border-radius: 12px;
        padding: 1rem;
        backdrop-filter: blur(10px);
        border: 1px solid rgba(255, 255, 255, 0.1);
    }
    
    /* Sidebar */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #16213e 0%, #0f3460 100%);
    }
    
    /* Metrics */
    [data-testid="stMetricValue"] {
        font-size: 2rem;
        font-weight: 700;
        color: #667eea;
    }
    
    /* Info boxes */
    .stAlert {
        background: rgba(102, 126, 234, 0.1);
        border-left: 4px solid #667eea;
        border-radius: 8px;
    }
</style>
""", unsafe_allow_html=True)


@st.cache_data
def load_data(file_path='data/air_quality_data.csv'):
    """
    Loads air quality data from CSV file.
    
    Args:
        file_path: Path to the CSV data file
        
    Returns:
        DataFrame containing air quality data or None if file not found
    """
    if not os.path.exists(file_path):
        st.error(f"Data file not found: {file_path}")
        st.info("Please run `python data_gen.py` first to generate the data.")
        return None
    
    try:
        df = pd.read_csv(file_path)
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        return df
    except Exception as e:
        st.error(f"Error loading data: {str(e)}")
        return None


def main():
    """
    Main application entry point.
    
    Renders the Streamlit dashboard with data overview, forecasting,
    and spatial coverage visualization tabs.
    """
    
    # Header
    st.title("AeroGuard Enterprise")
    st.markdown("### Air Quality Forecasting & Risk Assessment")
    st.markdown("---")
    
    # Sidebar
    with st.sidebar:
        st.header("Configuration")
        st.markdown("**System Status**")
        st.markdown("---")
        st.info("Enterprise air quality forecasting with spatial interpolation and predictive analytics.")
        
        # Model status
        import os
        model_exists = os.path.exists('models/prophet_pm25.pkl')
        if model_exists:
            st.success("Model: Trained")
        else:
            st.warning("Model: Not Trained")
    
    # Load data
    data = load_data()
    
    if data is None:
        st.warning("No data available. Please generate synthetic data first.")
        return
    
    # Create tabs
    tab1, tab2, tab3 = st.tabs(["Data Overview", "Forecast", "Spatial Coverage"])
    
    # ==================== TAB 1: DATA OVERVIEW ====================
    with tab1:
        # Data loaded confirmation
        st.toast("Data loaded successfully", icon="✓")
        
        # Display metrics
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric(
                label="Total Records",
                value=f"{len(data):,}"
            )
        
        with col2:
            st.metric(
                label="Active Sensors",
                value=data['sensor_id'].nunique()
            )
        
        with col3:
            st.metric(
                label="Time Range (Days)",
                value=f"{(data['timestamp'].max() - data['timestamp'].min()).days}"
            )
        
        with col4:
            st.metric(
                label="Parameters",
                value=len(['pm25', 'pm10', 'temperature', 'humidity', 'wind_speed', 'traffic_density'])
            )
        
        st.markdown("---")
        
        # Data overview
        st.subheader("Raw Data Preview")
        st.dataframe(
            data.head(100),
            use_container_width=True,
            height=400
        )
        
        # Data statistics
        st.markdown("---")
        st.subheader("Data Statistics")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("**Pollutant Ranges**")
            stats_df = data[['pm25', 'pm10']].describe().round(2)
            st.dataframe(stats_df, use_container_width=True)
        
        with col2:
            st.markdown("**Meteorological Ranges**")
            meteo_df = data[['temperature', 'humidity', 'wind_speed', 'traffic_density']].describe().round(2)
            st.dataframe(meteo_df, use_container_width=True)
        
        # Sensor locations
        st.markdown("---")
        st.subheader("Sensor Locations")
        sensor_info = data.groupby(['sensor_id', 'location_name', 'location_type', 'latitude', 'longitude']).size().reset_index(name='records')
        st.dataframe(sensor_info, use_container_width=True)
    
    # ==================== TAB 2: FORECAST ====================
    with tab2:
        import plotly.graph_objects as go
        from plotly.subplots import make_subplots
        from forecasting_engine import AirQualityForecaster, get_historical_context
        from utils.aqi_utils import get_risk_emoji
        
        st.subheader("12-Hour Air Quality Forecast")
        
        # Train/Load Model Button
        col1, col2 = st.columns([1, 4])
        with col1:
            if st.button("Train Model", use_container_width=True):
                with st.spinner("Training Prophet model..."):
                    forecaster = AirQualityForecaster()
                    metrics = forecaster.train(data)
                    st.success(f"✅ Model trained on {metrics['training_samples']:,} samples")
                    st.rerun()
        
        # Check if model exists
        forecaster = AirQualityForecaster()
        if not forecaster.load_model():
            st.warning("⚠️ Please train the model first by clicking the 'Train Model' button above.")
            return
        
        # Generate forecast
        with st.spinner("Generating 12-hour forecast..."):
            forecast = forecaster.predict(hours_ahead=12)
            historical = get_historical_context(data, hours=24)
        
        st.markdown("---")
        
        # Forecast Chart
        st.subheader("PM2.5 Concentration Forecast")
        
        fig = go.Figure()
        
        # Historical data
        fig.add_trace(go.Scatter(
            x=historical['timestamp'],
            y=historical['pm25_predicted'],
            name='Historical',
            line=dict(color='#667eea', width=2),
            mode='lines'
        ))
        
        # Forecast
        fig.add_trace(go.Scatter(
            x=forecast['ds'],
            y=forecast['pm25_predicted'],
            name='Forecast',
            line=dict(color='#f6ad55', width=3),
            mode='lines+markers'
        ))
        
        # Confidence interval
        fig.add_trace(go.Scatter(
            x=forecast['ds'],
            y=forecast['pm25_upper'],
            fill=None,
            mode='lines',
            line=dict(color='rgba(246, 173, 85, 0.2)'),
            showlegend=False,
            hoverinfo='skip'
        ))
        
        fig.add_trace(go.Scatter(
            x=forecast['ds'],
            y=forecast['pm25_lower'],
            fill='tonexty',
            mode='lines',
            line=dict(color='rgba(246, 173, 85, 0.2)'),
            name='95% Confidence',
            fillcolor='rgba(246, 173, 85, 0.2)'
        ))
        
        # Add risk zone backgrounds
        risk_zones = [
            (0, 50, 'rgba(0, 228, 0, 0.1)', 'Good'),
            (50, 100, 'rgba(255, 255, 0, 0.1)', 'Moderate'),
            (100, 150, 'rgba(255, 126, 0, 0.1)', 'Unhealthy (Sensitive)'),
            (150, 200, 'rgba(255, 0, 0, 0.1)', 'Unhealthy'),
            (200, 300, 'rgba(143, 63, 151, 0.1)', 'Very Unhealthy'),
        ]
        
        for y0, y1, color, label in risk_zones:
            fig.add_hrect(
                y0=y0, y1=y1,
                fillcolor=color,
                layer="below",
                line_width=0,
                annotation_text=label,
                annotation_position="right",
                annotation=dict(font_size=10, font_color="gray")
            )
        
        fig.update_layout(
            xaxis_title="Time",
            yaxis_title="PM2.5 (µg/m³)",
            hovermode='x unified',
            template='plotly_dark',
            height=500,
            showlegend=True,
            legend=dict(
                yanchor="top",
                y=0.99,
                xanchor="left",
                x=0.01
            )
        )
        
        st.plotly_chart(fig, use_container_width=True)
        
        # Forecast Details with Explanations
        st.markdown("---")
        st.subheader("Detailed Forecast & Explanations")
        
        # Display forecast cards
        for idx, row in forecast.iterrows():
            emoji = get_risk_emoji(row['risk_category'])
            
            with st.expander(
                f"{row['ds'].strftime('%I:%M %p')} - {emoji} {row['risk_category']} (PM2.5: {row['pm25_predicted']:.1f} µg/m³, AQI: {row['aqi']:.0f})",
                expanded=(idx < 3)  # Expand first 3 hours
            ):
                col1, col2 = st.columns([2, 1])
                
                with col1:
                    # Explanation
                    explanation = forecaster.generate_explanation(row)
                    st.markdown(f"**Explanation:**")
                    st.info(explanation)
                
                with col2:
                    # Metrics
                    st.metric("PM2.5", f"{row['pm25_predicted']:.1f} µg/m³")
                    st.metric("AQI", f"{row['aqi']:.0f}")
                    st.metric("Risk", row['risk_category'])
                
                # Contributing Factors
                st.markdown("**Contributing Factors:**")
                factor_cols = st.columns(4)
                with factor_cols[0]:
                    st.metric("Traffic", f"{row['traffic_density']:.0f}/100")
                with factor_cols[1]:
                    st.metric("Wind", f"{row['wind_speed']:.1f} km/h")
                with factor_cols[2]:
                    st.metric("Temp", f"{row['temperature']:.1f}°C")
                with factor_cols[3]:
                    st.metric("Humidity", f"{row['humidity']:.1f}%")
        
        # Summary Statistics
        st.markdown("---")
        st.subheader("Forecast Summary")
        
        sum_col1, sum_col2, sum_col3, sum_col4 = st.columns(4)
        
        with sum_col1:
            st.metric(
                "Avg PM2.5",
                f"{forecast['pm25_predicted'].mean():.1f} µg/m³"
            )
        
        with sum_col2:
            st.metric(
                "Peak PM2.5",
                f"{forecast['pm25_predicted'].max():.1f} µg/m³",
                f"at {forecast.loc[forecast['pm25_predicted'].idxmax(), 'ds'].strftime('%I:%M %p')}"
            )
        
        with sum_col3:
            # Most common risk category
            most_common = forecast['risk_category'].mode()[0]
            st.metric(
                "Dominant Risk",
                most_common
            )
        
        with sum_col4:
            # Hours in unhealthy range
            unhealthy_hours = len(forecast[forecast['pm25_predicted'] > 100])
            st.metric(
                "Unhealthy Hours",
                f"{unhealthy_hours}/12"
            )
    
    # ==================== TAB 3: MAP VIEW ====================
    with tab3:
        st.subheader("Spatial Pollution Map")
        st.markdown("Interactive heatmap showing interpolated PM2.5 levels across the city using Inverse Distance Weighting (IDW)")
        
        # Controls
        col1, col2, col3 = st.columns([2, 2, 1])
        
        with col1:
            resolution = st.slider(
                "Grid Resolution",
                min_value=20,
                max_value=80,
                value=50,
                step=10,
                help="Higher resolution = smoother map but slower generation"
            )
        
        with col2:
            show_sensors = st.checkbox("Show Sensor Markers", value=True)
        
        with col3:
            if st.button("Refresh", use_container_width=True):
                st.rerun()
        
        st.markdown("---")
        
        # Get latest sensor data
        latest_data = data.groupby('sensor_id').last().reset_index()
        
        # Display current sensor readings
        st.subheader("Current Sensor Readings")
        
        sensor_cols = st.columns(4)
        for idx, (_, sensor) in enumerate(latest_data.head(4).iterrows()):
            with sensor_cols[idx]:
                risk = get_risk_category(sensor['pm25'])
                emoji = get_risk_emoji(sensor['risk_category']) if 'risk_category' in sensor else "📍"
                st.metric(
                    f"{sensor['location_type']}",
                    f"{sensor['pm25']:.1f} µg/m³",
                    f"{risk}"
                )
        
        st.markdown("---")
        
        # Generate heatmap
        with st.spinner(f"Generating heatmap with {resolution}x{resolution} grid..."):
            
            # Get map center
            center_lat = latest_data['latitude'].mean()
            center_lon = latest_data['longitude'].mean()
            
            # Create heatmap
            heatmap_gen = HeatmapGenerator(center_lat, center_lon, zoom_start=11)
            folium_map = heatmap_gen.generate_heatmap(
                latest_data,
                resolution=resolution,
                show_sensors=show_sensors,
                show_legend=True
            )
            
            # Display map
            st.subheader("Interpolated Air Quality Heatmap")
            folium_static(folium_map, width=1200, height=600)
        
        # Map info
        st.markdown("---")
        st.subheader("Map Information")
        
        info_col1, info_col2 = st.columns(2)
        
        with info_col1:
            st.markdown("""
            **Interpolation Method:**
            - Inverse Distance Weighting (IDW)
            - Power parameter: 2
            - Grid resolution: {}x{}
            - Coverage: City bounding box + 10% margin
            """.format(resolution, resolution))
        
        with info_col2:
            st.markdown("""
            **Map Features:**
            - Green areas: Good air quality (0-50 µg/m³)
            - Yellow areas: Moderate (51-100 µg/m³)
            - Orange areas: Unhealthy for Sensitive (101-150 µg/m³)
            - Red areas: Unhealthy (151-200 µg/m³)
            - Purple areas: Very Unhealthy (201-300 µg/m³)
            - Maroon areas: Hazardous (300+ µg/m³)
            """)
        
        # Statistics
        st.markdown("---")
        st.subheader("Spatial Coverage Statistics")
        
        stat_col1, stat_col2, stat_col3, stat_col4 = st.columns(4)
        
        with stat_col1:
            st.metric("Sensors", len(latest_data))
        
        with stat_col2:
            st.metric("Avg PM2.5", f"{latest_data['pm25'].mean():.1f} µg/m³")
        
        with stat_col3:
            st.metric("Peak PM2.5", f"{latest_data['pm25'].max():.1f} µg/m³")
        
        with stat_col4:
            # Most common risk
            latest_data['risk'] = latest_data['pm25'].apply(get_risk_category)
            most_common_risk = latest_data['risk'].mode()[0]
            st.metric("Dominant Risk", most_common_risk)


if __name__ == "__main__":
    main()
