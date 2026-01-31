"""
AeroGuard - Air Quality Forecasting & Health Risk System
Main Streamlit Application
"""

import streamlit as st
import pandas as pd
import os

# Page configuration
st.set_page_config(
    page_title="AeroGuard - Air Quality Forecasting",
    page_icon="🌍",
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
    Load air quality data from CSV
    
    Args:
        file_path: Path to CSV file
        
    Returns:
        DataFrame with air quality data
    """
    if not os.path.exists(file_path):
        st.error(f"❌ Data file not found: {file_path}")
        st.info("💡 Please run `python data_gen.py` first to generate the data.")
        return None
    
    try:
        df = pd.read_csv(file_path)
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        return df
    except Exception as e:
        st.error(f"❌ Error loading data: {str(e)}")
        return None


def main():
    """Main application"""
    
    # Header
    st.title("🌍 AeroGuard")
    st.markdown("### Air Quality Forecasting & Health Risk System")
    st.markdown("---")
    
    # Sidebar
    with st.sidebar:
        st.header("⚙️ Configuration")
        st.markdown("**Stage 1**: Data Verification")
        st.markdown("---")
        st.info("👨‍💻 **Hack-AI-thon Project**\n\nBuilding end-to-end air quality forecasting with spatial interpolation and health risk assessment.")
    
    # Load data
    data = load_data()
    
    if data is not None:
        # Success message
        st.success("✅ Data loaded successfully!")
        
        # Display metrics
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric(
                label="📊 Total Records",
                value=f"{len(data):,}"
            )
        
        with col2:
            st.metric(
                label="📍 Sensors",
                value=data['sensor_id'].nunique()
            )
        
        with col3:
            st.metric(
                label="📅 Days",
                value=f"{(data['timestamp'].max() - data['timestamp'].min()).days}"
            )
        
        with col4:
            st.metric(
                label="🔬 Parameters",
                value=len(['pm25', 'pm10', 'temperature', 'humidity', 'wind_speed', 'traffic_density'])
            )
        
        st.markdown("---")
        
        # Data overview
        st.subheader("📋 Raw Data Preview")
        st.dataframe(
            data.head(100),
            use_container_width=True,
            height=400
        )
        
        # Data statistics
        st.markdown("---")
        st.subheader("📈 Data Statistics")
        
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
        st.subheader("📍 Sensor Locations")
        sensor_info = data.groupby(['sensor_id', 'location_name', 'location_type', 'latitude', 'longitude']).size().reset_index(name='records')
        st.dataframe(sensor_info, use_container_width=True)
        
    else:
        st.warning("⚠️ No data available. Please generate synthetic data first.")


if __name__ == "__main__":
    main()
