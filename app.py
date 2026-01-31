"""
AeroGuard - Air Quality Forecasting System

Production-grade air quality monitoring and prediction platform with spatial
interpolation, time-series forecasting, and risk assessment capabilities.
"""

import streamlit as st
import pandas as pd
import os
import time
from streamlit_option_menu import option_menu
import plotly.graph_objects as go
from datetime import datetime

# Import modules
from streamlit_folium import folium_static
from spatial_engine import HeatmapGenerator
from utils.aqi_utils import get_risk_category, get_risk_emoji, get_risk_color, calculate_aqi

# Page configuration
st.set_page_config(
    page_title="AeroGuard",
    page_icon="assets/favicon.png",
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

    /* Hide the top header "navbar" */
    /* header {visibility: hidden;} */
    /* [data-testid="stHeader"] {visibility: hidden;} */
    
    /* Remove the massive top padding from the main block */
    .block-container {
        padding-top: 1rem !important;
        padding-bottom: 5rem !important;
    }
    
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
    
    .hero-card {
        border-radius: 16px;
        padding: 32px;
        margin: 10px 0;
        border: 3px solid;
        box-shadow: 0 8px 16px rgba(0, 0, 0, 0.4);
    }
    
    .hero-card-safe {
        background: linear-gradient(135deg, rgba(0, 255, 0, 0.15), rgba(0, 200, 0, 0.1));
        border-color: #00ff00;
    }
    
    .hero-card-moderate {
        background: linear-gradient(135deg, rgba(255, 165, 0, 0.15), rgba(255, 140, 0, 0.1));
        border-color: #FFA500;
    }
    
    .hero-card-unhealthy {
        background: linear-gradient(135deg, rgba(255, 0, 0, 0.15), rgba(200, 0, 0, 0.1));
        border-color: #FF0000;
    }
    
    .green-pocket-card {
        background: linear-gradient(135deg, rgba(0, 255, 100, 0.1), rgba(0, 200, 80, 0.05));
        border: 2px solid rgba(0, 255, 100, 0.3);
        border-radius: 12px;
        padding: 20px;
        margin: 10px 0;
        cursor: pointer;
        transition: all 0.3s ease;
    }
    
    .green-pocket-card:hover {
        border-color: #00ff00;
        box-shadow: 0 4px 12px rgba(0, 255, 100, 0.3);
    }
    
    .ai-insight-box {
        background: linear-gradient(135deg, #2a2f3e 0%, #1e243e 100%);
        border-radius: 12px;
        padding: 24px;
        border-left: 5px solid #00d4ff;
        margin: 20px 0;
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


# Green Pockets Database (Famous parks by city)
GREEN_POCKETS = {
    "Mumbai": [
        {"name": "Sanjay Gandhi National Park", "distance": "25 km"},
        {"name": "Oval Maidan", "distance": "8 km"},
        {"name": "Shivaji Park", "distance": "12 km"},
        {"name": "Hanging Gardens", "distance": "15 km"}
    ],
    "Delhi": [
        {"name": "Lodhi Gardens", "distance": "10 km"},
        {"name": "India Gate", "distance": "5 km"},
        {"name": "Nehru Park", "distance": "8 km"},
        {"name": "Garden of Five Senses", "distance": "18 km"}
    ],
    "Bangalore": [
        {"name": "Cubbon Park", "distance": "6 km"},
        {"name": "Lalbagh Botanical Garden", "distance": "8 km"},
        {"name": "JP Park", "distance": "12 km"},
        {"name": "Bannerghatta National Park", "distance": "22 km"}
    ],
    "Pune": [
        {"name": "Osho Garden", "distance": "7 km"},
        {"name": "Pashan Lake", "distance": "10 km"},
        {"name": "Butterfly Park", "distance": "5 km"},
        {"name": "Baner Hill", "distance": "9 km"}
    ]
}


def get_personalized_health_advice(persona, aqi, pm25):
    """
    Provides persona-specific health advice.
    
    Args:
        persona: User profile type
        aqi: Air Quality Index
        pm25: PM2.5 concentration
        
    Returns:
        Dictionary with status, color, message, and card class
    """
    # Determine base risk level
    if aqi <= 50:
        base_status = "Safe"
        base_color = "#00ff00"
        card_class = "hero-card-safe"
    elif aqi <= 100:
        base_status = "Moderate"
        base_color = "#FFA500"
        card_class = "hero-card-moderate"
    else:
        base_status = "Unhealthy"
        base_color = "#FF0000"
        card_class = "hero-card-unhealthy"
    
    # Adjust for persona
    if persona == "Elderly / Child" or persona == "Respiratory Sensitive":
        if aqi > 35:
            return {
                "status": "High Risk",
                "color": "#FF0000",
                "message": f"AQI {aqi} is dangerous for sensitive groups. Stay indoors and rest.",
                "card_class": "hero-card-unhealthy"
            }
        elif aqi > 50:
            return {
                "status": "Caution",
                "color": "#FFA500",
                "message": f"Sensitive groups should limit outdoor activities. Current AQI: {aqi}",
                "card_class": "hero-card-moderate"
            }
    
    if persona == "Athlete / Outdoor Worker":
        if aqi < 50:
            return {
                "status": "Perfect",
                "color": "#00ff00",
                "message": f"Air is pristine! Great conditions for your training. AQI: {aqi}",
                "card_class": "hero-card-safe"
            }
        elif aqi > 100:
            return {
                "status": "Warning",
                "color": "#FF0000",
                "message": f"Avoid high-intensity training. AQI {aqi} poses respiratory stress.",
                "card_class": "hero-card-unhealthy"
            }
    
    # Default messages
    if aqi < 50:
        message = f"Air quality is excellent. Enjoy outdoor activities! AQI: {aqi}"
    elif aqi < 100:
        message = f"Air quality is acceptable. Moderate activities are safe. AQI: {aqi}"
    else:
        message = f"Air quality is poor. Limit outdoor exposure. AQI: {aqi}"
    
    return {
        "status": base_status,
        "color": base_color,
        "message": message,
        "card_class": card_class
    }


def calculate_safe_duration(forecast_df, current_pm25, persona):
    """
    Calculates safe exposure duration based on forecast and persona.
    
    Args:
        forecast_df: DataFrame with forecast data (must have 'pm25_predicted' column)
        current_pm25: Current PM2.5 level
        persona: User persona type
        
    Returns:
        Safe duration in minutes
    """
    # Define thresholds based on persona
    if persona in ["Athlete / Outdoor Worker", "Respiratory Sensitive", "Elderly / Child"]:
        threshold = 35  # Stricter for sensitive groups
    else:
        threshold = 60  # Standard for general public
    
    # If current PM2.5 is already bad, immediate risk
    if current_pm25 > threshold:
        return 0
    
    # Count consecutive hours below threshold in forecast
    safe_hours = 0
    for _, row in forecast_df.iterrows():
        if row['pm25_predicted'] <= threshold:
            safe_hours += 1
        else:
            break  # Stop at first hour that exceeds threshold
    
    # Convert to minutes (each row is 1 hour in forecast)
    safe_minutes = safe_hours * 60
    
    # Cap at 240 minutes (4 hours) for display purposes
    return min(safe_minutes, 240)


def calculate_fresh_air_timer(safe_minutes):
    """
    Determines color based on safe duration.
    
    Args:
        safe_minutes: Safe exposure time in minutes
        
    Returns:
        Tuple of (minutes, color)
    """
    if safe_minutes > 120:
        return (safe_minutes, "#00FF9D")  # Green - Safe
    elif safe_minutes > 60:
        return (safe_minutes, "#FF9900")  # Orange - Warning
    else:
        return (safe_minutes, "#FF4B4B")  # Red - Danger


def render_fresh_air_ring(minutes, color):
    """
    Renders enhanced SVG glowing ring component with Solar Eclipse design.
    
    Args:
        minutes: Safe exposure time in minutes
        color: Hex color code for ring
        
    Returns:
        HTML string with enhanced SVG ring component
    """
    # Determine gradient colors based on risk
    if color == "#00FF9D":  # Safe (Green)
        grad_start = "#00FF9D"
        grad_end = "#00C9FF"
    elif color == "#FF9900":  # Warning (Orange)
        grad_start = "#FF9900"
        grad_end = "#FF5E00"
    else:  # Danger (Red)
        grad_start = "#FF4B4B"
        grad_end = "#FF0000"
    
    # Format display text
    if minutes >= 240:
        display_text = "240+"
        subtext = "Safe Indefinitely"
    elif minutes >= 60:
        display_text = f"{minutes // 60}h {minutes % 60}m" if minutes % 60 else f"{minutes // 60}h"
        subtext = "Safe Exposure"
    else:
        display_text = f"{minutes}"
        subtext = "Mins Safe"
    
    # Calculate stroke offset for animation (full circle = 283)
    progress = min(minutes, 60) / 60  # Cap at 60 mins for visual consistency
    stroke_offset = 283 - (283 * progress)
    
    return f"""
    <div style="display: flex; justify-content: center; align-items: center; padding: 20px;">
        <div style="position: relative; width: 220px; height: 220px;">
            <svg viewBox="0 0 100 100" style="transform: rotate(-90deg); width: 100%; height: 100%;">
                <defs>
                    <linearGradient id="ringGradient" x1="0%" y1="0%" x2="100%" y2="0%">
                        <stop offset="0%" style="stop-color:{grad_end}; stop-opacity:1" />
                        <stop offset="100%" style="stop-color:{grad_start}; stop-opacity:1" />
                    </linearGradient>
                    <filter id="glow">
                        <feGaussianBlur stdDeviation="2.5" result="coloredBlur"/>
                        <feMerge>
                            <feMergeNode in="coloredBlur"/>
                            <feMergeNode in="SourceGraphic"/>
                        </feMerge>
                    </filter>
                </defs>
                <!-- Background circle -->
                <circle cx="50" cy="50" r="45" fill="none" stroke="#1E232F" stroke-width="8" />
                <!-- Animated gradient ring -->
                <circle cx="50" cy="50" r="45" fill="none" stroke="url(#ringGradient)" stroke-width="8"
                        stroke-linecap="round"
                        stroke-dasharray="283"
                        stroke-dashoffset="{stroke_offset}"
                        style="filter: url(#glow); transition: stroke-dashoffset 1.5s ease-out;" />
            </svg>
            <div style="position: absolute; top: 50%; left: 50%; transform: translate(-50%, -50%); text-align: center; font-family: 'Inter', 'Roboto', sans-serif;">
                <div style="font-size: 48px; font-weight: 800; color: #FFFFFF; text-shadow: 0 0 10px {grad_start};">
                    {display_text}
                </div>
                <div style="font-size: 10px; color: #8b9bb4; letter-spacing: 2px; text-transform: uppercase; margin-top: 5px;">
                    {subtext}
                </div>
            </div>
        </div>
    </div>
    <div style="text-align: center; margin-top: 5px;">
        <div style="font-size: 16px; font-weight: 600; color: #ffffff;">Fresh Air Timer</div>
    </div>
    """


def generate_ai_insight(traffic_reduction, current_pm25):
    """
    Generates AI insight based on traffic reduction simulation.
    
    Args:
        traffic_reduction: Percentage of traffic reduction
        current_pm25: Current PM2.5 level
        
    Returns:
        Formatted insight string
    """
    if traffic_reduction == 0:
        return "Adjust the slider to see how traffic reduction policies would impact air quality."
    
    # Calculate projected reduction (simplified model: 1% traffic = ~0.3% PM2.5 reduction)
    pm25_reduction = current_pm25 * (traffic_reduction * 0.003)
    projected_pm25 = current_pm25 - pm25_reduction
    
    old_status = "Unhealthy" if current_pm25 > 100 else "Moderate" if current_pm25 > 50 else "Good"
    new_status = "Unhealthy" if projected_pm25 > 100 else "Moderate" if projected_pm25 > 50 else "Good"
    
    insight = f"Reducing traffic by {traffic_reduction}% would lower peak PM2.5 levels by ~{pm25_reduction:.1f}µg/m³"
    
    if old_status != new_status:
        insight += f", moving the air quality status from {old_status} to {new_status}."
    else:
        insight += f", improving air quality while maintaining {new_status} status."
    
    return insight


def render_boot_sequence(city_name="Mumbai"):
    """
    Renders a boot sequence animation on first load.
    
    Args:
        city_name: Name of the selected city
    """
    boot_placeholder = st.empty()
    
    with boot_placeholder.container():
        st.markdown("""
        <div style="display: flex; justify-content: center; align-items: center; height: 60vh; flex-direction: column;">
            <div style="text-align: center;">
        """, unsafe_allow_html=True)
        
        if os.path.exists("assets/logo.png"):
            st.image("assets/logo.png", width=300)
        else:
            st.markdown("""
                <h1 style="color: #00d4ff; font-size: 48px; font-weight: 900; margin-bottom: 30px;">
                    AEROGUARD
                </h1>
            """, unsafe_allow_html=True)
            
        st.markdown("""
                <div style="font-size: 14px; color: #8b949e; letter-spacing: 2px; text-transform: uppercase; margin-top: 20px;">
                    Air Quality Intelligence System
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        time.sleep(0.8)
        
        st.markdown("<br><br>", unsafe_allow_html=True)
        
        # Boot sequence steps
        steps = [
            "Initialize AeroGuard Protocol v2.4...",
            "Establishing Secure Handshake...",
            "Requesting Geospatial Permissions... [ACCESS GRANTED]",
            f"Calibrating Sensors in {city_name}...",
            "System Online."
        ]
        
        progress_bar = st.progress(0)
        status_text = st.empty()
        
        for i, step in enumerate(steps):
            status_text.markdown(f"<div style='color: #00d4ff; font-size: 14px; text-align: center;'>{step}</div>", unsafe_allow_html=True)
            progress_bar.progress((i + 1) / len(steps))
            time.sleep(0.5)
        
        time.sleep(0.3)
    
    # Clear the boot sequence
    boot_placeholder.empty()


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


def render_dashboard_page(data):
    """Dashboard page with Hero Card and Fresh Air Timer"""
    from forecasting_engine import AirQualityForecaster
    
    st.title("Dashboard")
    st.markdown("### Real-Time Air Quality Status")
    
    # Get persona from session state
    persona = st.session_state.get('selected_persona', 'General Public')
    
    # Get latest readings
    latest_data = data.groupby('sensor_id').last().reset_index()
    avg_pm25 = latest_data['pm25'].mean()
    avg_aqi = calculate_aqi(avg_pm25)
    
    # Generate forecast for dynamic timer calculation
    forecaster = AirQualityForecaster()
    forecast_available = False
    safe_minutes = 0
    
    if forecaster.load_model():
        try:
            forecast = forecaster.predict(hours_ahead=12)
            safe_minutes = calculate_safe_duration(forecast, avg_pm25, persona)
            forecast_available = True
        except Exception as e:
            # Fallback to static calculation if forecast fails
            st.warning("⚠️ Forecast unavailable. Using static estimate.", icon="⚠️")
            # Simple fallback based on current AQI
            if avg_aqi < 50:
                safe_minutes = 240
            elif avg_aqi < 100:
                safe_minutes = 120
            else:
                safe_minutes = 60
    else:
        # Model not trained - use static fallback
        if avg_aqi < 50:
            safe_minutes = 240
        elif avg_aqi < 100:
            safe_minutes = 120
        else:
            safe_minutes = 60
    
    # Hero Section: Status Card & Fresh Air Ring
    col1, col2 = st.columns([1, 1])
    
    with col1:
        # Real-Time AQI Hero Card
        advice = get_personalized_health_advice(persona, avg_aqi, avg_pm25)
        
        hero_html = f"""
        <div class="{advice['card_class']} hero-card">
            <div style="font-size: 18px; color: #8b949e; margin-bottom: 10px;">
                REAL-TIME AQI
            </div>
            <div style="font-size: 72px; font-weight: 900; color: {advice['color']}; margin: 20px 0;">
                {avg_aqi:.0f}
            </div>
            <div style="font-size: 24px; font-weight: 600; color: {advice['color']}; margin: 15px 0;">
                {advice['status']}
            </div>
            <div style="color: #c9d1d9; font-size: 16px; line-height: 1.6; margin-top: 20px;">
                {advice['message']}
            </div>
        </div>
        """
        st.markdown(hero_html, unsafe_allow_html=True)
    
    with col2:
        # Dynamic Fresh Air Ring
        minutes, ring_color = calculate_fresh_air_timer(safe_minutes)
        ring_html = render_fresh_air_ring(minutes, ring_color)
        st.markdown(ring_html, unsafe_allow_html=True)
    
    st.markdown("---")
    
    # Key Metrics
    st.subheader("System Metrics")
    
    metric_col1, metric_col2, metric_col3, metric_col4 = st.columns(4)
    
    with metric_col1:
        st.metric("Total Records", f"{len(data):,}")
    
    with metric_col2:
        st.metric("Active Sensors", data['sensor_id'].nunique())
    
    with metric_col3:
        st.metric("Average PM2.5", f"{avg_pm25:.1f} µg/m³")
    
    with metric_col4:
        avg_temp = latest_data['temperature'].mean()
        st.metric("Temperature", f"{avg_temp:.1f}°C")
    
    st.markdown("---")
    
    # Current sensor readings
    st.subheader("Sensor Network Status")
    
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


def render_analytics_page(data):
    """Analytics page with Policy Simulator and AI Insights"""
    from forecasting_engine import AirQualityForecaster, get_historical_context
    
    st.title("Analytics")
    st.markdown("### 12-Hour Air Quality Forecast")
    
    col1, col2 = st.columns([1, 4])
    
    with col1:
        if st.button("Train Model", use_container_width=True):
            with st.spinner("Training Prophet model..."):
                forecaster = AirQualityForecaster()
                metrics = forecaster.train(data)
                st.toast("Model trained successfully", icon="✅")
    
    forecaster = AirQualityForecaster()
    if not forecaster.load_model():
        st.warning("No trained model found. Please train the model first.")
        return
    
    forecast = forecaster.predict(hours_ahead=12)
    
    st.markdown("---")
    
    # Policy Simulator
    st.subheader("Policy Simulator: Traffic Emission Control")
    
    traffic_reduction = st.slider(
        "Reduce Traffic Emissions by (%)",
        min_value=0,
        max_value=50,
        value=0,
        step=5,
        help="Simulate the impact of traffic reduction policies on air quality"
    )
    
    # Calculate projected values
    current_pm25 = forecast['pm25_predicted'].mean()
    forecast['pm25_projected'] = forecast['pm25_predicted'] * (1 - (traffic_reduction * 0.003))
    
    # AI Insight Box
    insight = generate_ai_insight(traffic_reduction, current_pm25)
    
    insight_html = f"""
    <div class="ai-insight-box">
        <div style="font-size: 16px; font-weight: 600; color: #00d4ff; margin-bottom: 12px;">
            AI INSIGHT
        </div>
        <div style="color: #c9d1d9; font-size: 15px; line-height: 1.7;">
            {insight}
        </div>
    </div>
    """
    st.markdown(insight_html, unsafe_allow_html=True)
    
    st.markdown("---")
    
    # Forecast Chart
    st.subheader("PM2.5 Concentration Forecast")
    
    fig = go.Figure()
    
    historical = get_historical_context(data, hours=24)
    
    # Historical data
    fig.add_trace(go.Scatter(
        x=historical['timestamp'],
        y=historical['pm25_predicted'],
        mode='lines',
        name='Historical',
        line=dict(color='#8b949e', width=2),
        showlegend=True
    ))
    
    # Actual forecast
    fig.add_trace(go.Scatter(
        x=forecast['ds'],
        y=forecast['pm25_predicted'],
        mode='lines+markers',
        name='Forecast (Current)',
        line=dict(color='#00d4ff', width=3),
        marker=dict(size=8, symbol='circle'),
        showlegend=True
    ))
    
    # Projected forecast (if traffic reduction applied)
    if traffic_reduction > 0:
        fig.add_trace(go.Scatter(
            x=forecast['ds'],
            y=forecast['pm25_projected'],
            mode='lines+markers',
            name=f'Projected (-{traffic_reduction}% Traffic)',
            line=dict(color='#00ff00', width=3, dash='dash'),
            marker=dict(size=8, symbol='diamond'),
            showlegend=True
        ))
    
    # Confidence interval
    fig.add_trace(go.Scatter(
        x=forecast['ds'].tolist() + forecast['ds'].tolist()[::-1],
        y=forecast['pm25_upper'].tolist() + forecast['pm25_lower'].tolist()[::-1],
        fill='toself',
        fillcolor='rgba(0, 212, 255, 0.2)',
        line=dict(color='rgba(255,255,255,0)'),
        name='95% Confidence',
        showlegend=True
    ))
    
    # AQI zones
    fig.add_hrect(y0=0, y1=50, fillcolor="rgba(0,228,0,0.1)", line_width=0, annotation_text="Good", annotation_position="right")
    fig.add_hrect(y0=50, y1=100, fillcolor="rgba(255,255,0,0.1)", line_width=0, annotation_text="Moderate", annotation_position="right")
    fig.add_hrect(y0=100, y1=150, fillcolor="rgba(255,126,0,0.1)", line_width=0, annotation_text="Unhealthy", annotation_position="right")
    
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
    
    # Forecast Summary
    st.subheader("Forecast Summary")
    
    sum_col1, sum_col2, sum_col3, sum_col4 = st.columns(4)
    
    with sum_col1:
        actual_peak = forecast['pm25_predicted'].max()
        projected_peak = forecast['pm25_projected'].max() if traffic_reduction > 0 else actual_peak
        st.metric(
            "Peak PM2.5",
            f"{projected_peak:.1f} µg/m³",
            delta=f"{projected_peak - actual_peak:.1f}" if traffic_reduction > 0 else None,
            delta_color="inverse"
        )
    
    with sum_col2:
        st.metric("Minimum PM2.5", f"{forecast['pm25_predicted'].min():.1f} µg/m³")
    
    with sum_col3:
        st.metric("Average AQI", f"{forecast['aqi'].mean():.0f}")
    
    with sum_col4:
        unhealthy_hours = len(forecast[forecast['pm25_predicted'] > 100])
        st.metric("Unhealthy Hours", f"{unhealthy_hours}/12")


def render_geospatial_page(data):
    """Geospatial page with heatmap and Green Pockets navigator"""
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
    avg_pm25 = latest_data['pm25'].mean()
    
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
    
    # Nearby Green Pockets (Hyper-Local Intelligence)
    st.subheader("Nearby Green Pockets - Safe Zones")
    st.markdown("*Areas with significantly cleaner air, ideal for outdoor activities*")
    
    # Determine city (default to Mumbai if unknown)
    city = st.session_state.get('selected_city', 'Mumbai')
    if city not in GREEN_POCKETS:
        city = 'Mumbai'
    
    green_pockets = GREEN_POCKETS[city]
    
    pocket_cols = st.columns(2)
    for idx, pocket in enumerate(green_pockets):
        with pocket_cols[idx % 2]:
            # Calculate simulated AQI (30-40% lower than city average)
            pocket_pm25 = avg_pm25 * 0.65  # 35% reduction
            pocket_aqi = calculate_aqi(pocket_pm25)
            
            pocket_html = f"""
            <div class="green-pocket-card">
                <div style="font-size: 18px; font-weight: 600; color: #00ff00; margin-bottom: 10px;">
                    {pocket['name']}
                </div>
                <div style="font-size: 14px; color: #8b949e; margin-bottom: 12px;">
                    Distance: {pocket['distance']}
                </div>
                <div style="display: flex; justify-content: space-between; align-items: center; margin-top: 15px;">
                    <div>
                        <div style="font-size: 12px; color: #8b949e;">AQI</div>
                        <div style="font-size: 28px; font-weight: 700; color: #00ff00;">
                            {pocket_aqi:.0f}
                        </div>
                    </div>
                    <div>
                        <div style="font-size: 12px; color: #8b949e;">PM2.5</div>
                        <div style="font-size: 20px; font-weight: 600; color: #00d4ff;">
                            {pocket_pm25:.1f}
                        </div>
                    </div>
                </div>
                <div style="margin-top: 15px; padding-top: 12px; border-top: 1px solid rgba(0, 255, 100, 0.2);">
                    <span style="color: #00ff00; font-size: 13px; font-weight: 600;">
                        {abs(pocket_aqi - calculate_aqi(avg_pm25)):.0f} points cleaner than city average
                    </span>
                </div>
            </div>
            """
            st.markdown(pocket_html, unsafe_allow_html=True)
    
    st.markdown("---")
    
    # Spatial Coverage Statistics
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
    **AeroGuard** is a production-grade air quality monitoring and prediction system.
    
    - Real-time sensor data ingestion
    - Multi-variate time-series forecasting
    - Spatial interpolation for complete citywide coverage
    - WHO-compliant risk classification
    - Personalized health recommendations
    - Policy impact simulation
    """)


def main():
    """
    Main application entry point with sidebar navigation.
    """
    
    # Initialize session state
    if 'selected_persona' not in st.session_state:
        st.session_state['selected_persona'] = 'General Public'
    if 'selected_city' not in st.session_state:
        st.session_state['selected_city'] = 'Mumbai'
    if 'booted' not in st.session_state:
        st.session_state['booted'] = False
    
    # Run boot sequence only once per session
    if not st.session_state['booted']:
        render_boot_sequence(st.session_state['selected_city'])
        st.session_state['booted'] = True
        st.rerun()  # Rerun to show the main app after boot
    
    with st.sidebar:
        # Logo
        if os.path.exists("assets/logo.png"):
            st.image("assets/logo.png", width=200)
        else:
            st.title("AeroGuard")
        
        st.markdown("---")
        
        # User Context Section
        st.markdown("### User Context")
        
        selected_persona = st.selectbox(
            "Select Persona",
            options=["General Public", "Athlete / Outdoor Worker", "Elderly / Child", "Respiratory Sensitive"],
            key="persona_selector",
            label_visibility="collapsed"
        )
        st.session_state['selected_persona'] = selected_persona
        
        st.markdown("---")
        
        # Navigation Menu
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
    
    # Load data
    data = load_data()
    
    if data is None:
        st.warning("No data available. Please generate synthetic data first.")
        return
    
    # Route to pages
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
