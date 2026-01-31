"""
AeroGuard Enterprise - Air Quality Forecasting System

Production-grade air quality monitoring and prediction platform with spatial
interpolation, time-series forecasting, and risk assessment capabilities.
"""

import streamlit as st
import pandas as pd
import os
from streamlit_option_menu import option_menu
import plotly.graph_objects as go
from datetime import datetime

# Import modules
from streamlit_folium import folium_static
from spatial_engine import HeatmapGenerator
from utils.aqi_utils import get_risk_category, get_risk_emoji, get_risk_color, calculate_aqi

# Page configuration
st.set_page_config(
    page_title="AeroGuard Enterprise",
    page_icon="AG",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS - Dark Mode SaaS Styling
st.markdown("""
<style>
    /* Hide the 3-dot menu in the top right */
    #MainMenu {visibility: hidden;}
    
    /* Hide the 'Deploy' button if visible */
    .stDeployButton {display: none;}
    
    /* Hide the footer "Made with Streamlit" */
    footer {visibility: hidden;}
    
    /* Dark mode background */
    .stApp {
        background-color: #0e1117;
    }
    
    /* Custom metric cards */
    .metric-card {
        background: linear-gradient(135deg, #1a1f2e 0%, #16213e 100%);
        border-radius: 12px;
        padding: 24px;
        border: 1px solid rgba(255, 255, 255, 0.1);
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.3);
        margin: 10px 0;
    }
    
    .status-indicator {
        display: inline-block;
        width: 12px;
        height: 12px;
        border-radius: 50%;
        margin-right: 10px;
        animation: pulse 2s infinite;
    }
    
    .status-safe {
        background-color: #00ff00;
        box-shadow: 0 0 10px #00ff00;
    }
    
    .status-warning {
        background-color: #ff0000;
        box-shadow: 0 0 10px #ff0000;
    }
    
    @keyframes pulse {
        0%, 100% { opacity: 1; }
        50% { opacity: 0.5; }
    }
    
    /* Sidebar styling */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0f1419 0%, #1a1f2e 100%);
    }
    
    /* Professional card styling */
    .stat-card {
        background: rgba(30, 58, 138, 0.3);
        border: 1px solid rgba(100, 126, 234, 0.3);
        border-radius: 8px;
        padding: 16px;
        margin: 8px 0;
    }
    
    .stat-value {
        font-size: 28px;
        font-weight: 700;
        color: #00d4ff;
        margin: 8px 0;
    }
    
    .stat-label {
        font-size: 14px;
        color: #8b949e;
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


def render_fresh_air_timer(current_pm25, threshold=50):
    """
    Renders custom Fresh Air Timer card with status indicator.
    
    Args:
        current_pm25: Current PM2.5 value
        threshold: Safe threshold (default 50 µg/m³)
    """
    is_safe = current_pm25 < threshold
    status_class = "status-safe" if is_safe else "status-warning"
    status_text = "Air Quality: Safe" if is_safe else "Air Quality: Warning"
    
    # Calculate safe hours (simplified)
    if is_safe:
        hours_safe = 24
    else:
        hours_safe = max(0, int(24 - ((current_pm25 - threshold) / 10)))
    
    card_html = f"""
    <div class="metric-card">
        <h3 style="margin: 0 0 10px 0; color: #ffffff; font-size: 18px; font-weight: 600;">
            <span class="status-indicator {status_class}"></span>
            {status_text}
        </h3>
        <div style="font-size: 36px; font-weight: bold; color: #00d4ff; margin: 12px 0;">
            {hours_safe}h
        </div>
        <div style="color: #8b949e; font-size: 14px; margin-top: 8px;">
            Fresh Air Timer
        </div>
        <div style="color: #6e7681; font-size: 12px; margin-top: 8px;">
            Current PM2.5: {current_pm25:.1f} µg/m³
        </div>
    </div>
    """
    
    st.markdown(card_html, unsafe_allow_html=True)


def render_dashboard_page(data):
    """Dashboard page with key metrics"""
    st.title("Dashboard")
    st.markdown("### System Overview")
    
    # Get latest readings
    latest_data = data.groupby('sensor_id').last().reset_index()
    avg_pm25 = latest_data['pm25'].mean()
    
    # Fresh Air Timer
    col1, col2 = st.columns([1, 2])
    
    with col1:
        render_fresh_air_timer(avg_pm25)
    
    with col2:
        # Key metrics
        subcol1, subcol2, subcol3 = st.columns(3)
        
        with subcol1:
            st.metric(
                label="Total Records",
                value=f"{len(data):,}"
            )
        
        with subcol2:
            st.metric(
                label="Active Sensors",
                value=data['sensor_id'].nunique()
            )
        
        with subcol3:
            st.metric(
                label="Average PM2.5",
                value=f"{avg_pm25:.1f} µg/m³"
            )
    
    st.markdown("---")
    
    # Current sensor readings
    st.subheader("Current Sensor Readings")
    
    sensor_cols = st.columns(4)
    for idx, (_, sensor) in enumerate(latest_data.head(4).iterrows()):
        with sensor_cols[idx]:
            risk = get_risk_category(sensor['pm25'])
            color = get_risk_color(risk)
            
            st.markdown(f"""
            <div class="stat-card">
                <div class="stat-label">{sensor['location_type']}</div>
                <div class="stat-value">{sensor['pm25']:.1f}</div>
                <div class="stat-label">PM2.5 µg/m³</div>
                <div style="color: {color}; font-size: 12px; margin-top: 8px;">{risk}</div>
            </div>
            """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    # Data preview
    st.subheader("Raw Data Preview")
    st.dataframe(
        data.head(100),
        use_container_width=True,
        height=400
    )


def render_analytics_page(data):
    """Analytics page with forecast"""
    from forecasting_engine import AirQualityForecaster, get_historical_context
    
    st.title("Analytics")
    st.markdown("### 12-Hour Air Quality Forecast")
    
    col1, col2 = st.columns([1, 4])
    
    with col1:
        if st.button("Train Model", use_container_width=True):
            with st.spinner("Training Prophet model..."):
                forecaster = AirQualityForecaster()
                metrics = forecaster.train(data)
                st.toast("Model trained successfully", icon="✓")
    
    forecaster = AirQualityForecaster()
    if not forecaster.load_model():
        st.warning("No trained model found. Please train the model first.")
        return
    
    forecast = forecaster.predict(hours_ahead=12)
    
    st.markdown("---")
    
    st.subheader("PM2.5 Concentration Forecast")
    
    fig = go.Figure()
    
    historical = get_historical_context(data, hours=24)
    
    fig.add_trace(go.Scatter(
        x=historical['timestamp'],
        y=historical['pm25_predicted'],
        mode='lines',
        name='Historical',
        line=dict(color='#8b949e', width=2),
        showlegend=True
    ))
    
    fig.add_trace(go.Scatter(
        x=forecast['ds'],
        y=forecast['pm25_predicted'],
        mode='lines+markers',
        name='Forecast',
        line=dict(color='#00d4ff', width=3),
        marker=dict(size=8, symbol='circle'),
        showlegend=True
    ))
    
    fig.add_trace(go.Scatter(
        x=forecast['ds'].tolist() + forecast['ds'].tolist()[::-1],
        y=forecast['pm25_upper'].tolist() + forecast['pm25_lower'].tolist()[::-1],
        fill='toself',
        fillcolor='rgba(0, 212, 255, 0.2)',
        line=dict(color='rgba(255,255,255,0)'),
        name='95% Confidence',
        showlegend=True
    ))
    
    fig.add_hrect(y0=0, y1=50, fillcolor="rgba(0,228,0,0.1)", line_width=0, annotation_text="Good", annotation_position="right")
    fig.add_hrect(y0=50, y1=100, fillcolor="rgba(255,255,0,0.1)", line_width=0, annotation_text="Moderate", annotation_position="right")
    fig.add_hrect(y0=100, y1=150, fillcolor="rgba(255,126,0,0.1)", line_width=0, annotation_text="Unhealthy (S)", annotation_position="right")
    
    fig.update_layout(
        template='plotly_dark',
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        xaxis_title="Time",
        yaxis_title="PM2.5 (µg/m³)",
        height=500,
        margin=dict(l=20, r=20, t=20, b=20),
        hovermode='x unified',
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
    )
    
    st.plotly_chart(fig, use_container_width=True)
    
    st.markdown("---")
    st.subheader("Forecast Summary")
    
    sum_col1, sum_col2, sum_col3, sum_col4 = st.columns(4)
    
    with sum_col1:
        st.metric(
            "Peak PM2.5",
            f"{forecast['pm25_predicted'].max():.1f} µg/m³"
        )
    
    with sum_col2:
        st.metric(
            "Minimum PM2.5",
            f"{forecast['pm25_predicted'].min():.1f} µg/m³"
        )
    
    with sum_col3:
        st.metric(
            "Average AQI",
            f"{forecast['aqi'].mean():.0f}"
        )
    
    with sum_col4:
        unhealthy_hours = len(forecast[forecast['pm25_predicted'] > 100])
        st.metric(
            "Unhealthy Hours",
            f"{unhealthy_hours}/12"
        )


def render_geospatial_page(data):
    """Geospatial page with heatmap"""
    st.title("Geospatial")
    st.markdown("### Spatial Pollution Coverage")
    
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
    
    latest_data = data.groupby('sensor_id').last().reset_index()
    
    with st.spinner(f"Generating heatmap with {resolution}x{resolution} grid..."):
        
        center_lat = latest_data['latitude'].mean()
        center_lon = latest_data['longitude'].mean()
        
        heatmap_gen = HeatmapGenerator(center_lat, center_lon, zoom_start=11)
        folium_map = heatmap_gen.generate_heatmap(
            latest_data,
            resolution=resolution,
            show_sensors=show_sensors,
            show_legend=True
        )
        
        st.subheader("Interpolated Air Quality Heatmap")
        folium_static(folium_map, width=1200, height=600)
    
    st.markdown("---")
    st.subheader("Spatial Coverage Statistics")
    
    stat_col1, stat_col2, stat_col3, stat_col4 = st.columns(4)
    
    with stat_col1:
        st.metric("Grid Points", f"{resolution * resolution:,}")
    
    with stat_col2:
        st.metric("Coverage Area", f"{(latest_data['latitude'].max() - latest_data['latitude'].min()) * 111:.1f} km")
    
    with stat_col3:
        st.metric("Interpolation Method", "IDW")
    
    with stat_col4:
        st.metric("Active Sensors", len(latest_data))


def render_settings_page():
    """Settings page"""
    st.title("Settings")
    st.markdown("### System Configuration")
    
    st.info("Enterprise air quality forecasting platform with real-time monitoring and predictive analytics.")
    
    st.markdown("---")
    
    st.subheader("Model Information")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("**Forecasting Algorithm:**")
        st.text("Facebook Prophet")
        
        st.markdown("**Interpolation Method:**")
        st.text("Inverse Distance Weighting (IDW)")
    
    with col2:
        st.markdown("**WHO Compliance:**")
        st.text("Air Quality Guidelines 2021")
        
        st.markdown("**Forecast Horizon:**")
        st.text("12 hours")
    
    st.markdown("---")
    
    st.subheader("About")
    st.markdown("""
    **AeroGuard Enterprise** is a production-grade air quality monitoring and prediction system.
    
    - Real-time sensor data ingestion
    - Multi-variate time-series forecasting
    - Spatial interpolation for complete citywide coverage
    - WHO-compliant risk classification
    """)


def main():
    """
    Main application entry point with sidebar navigation.
    """
    
    with st.sidebar:
        st.title("AeroGuard")
        st.markdown("<p style='color: #8b949e; font-size: 14px;'>Enterprise Platform</p>", unsafe_allow_html=True)
        
        selected = option_menu(
            menu_title=None,
            options=["Dashboard", "Analytics", "Geospatial", "Settings"],
            icons=["speedometer2", "graph-up-arrow", "map", "gear"],
            menu_icon="cast",
            default_index=0,
            styles={
                "container": {"padding": "0!important", "background-color": "transparent"},
                "icon": {"color": "#00d4ff", "font-size": "18px"},
                "nav-link": {
                    "font-size": "16px",
                    "text-align": "left",
                    "margin": "0px",
                    "padding": "12px 16px",
                    "--hover-color": "#1a1f2e",
                },
                "nav-link-selected": {"background-color": "#1e3a8a"},
            }
        )
        
        st.markdown("---")
        
        model_exists = os.path.exists('models/prophet_pm25.pkl')
        if model_exists:
            st.success("Model: Trained")
        else:
            st.warning("Model: Not Trained")
    
    data = load_data()
    
    if data is None:
        st.warning("No data available. Please generate synthetic data first.")
        return
    
    if selected == "Dashboard":
        render_dashboard_page(data)
    elif selected == "Analytics":
        render_analytics_page(data)
    elif selected == "Geospatial":
        render_geospatial_page(data)
    elif selected == "Settings":
        render_settings_page()


if __name__ == "__main__":
    main()
