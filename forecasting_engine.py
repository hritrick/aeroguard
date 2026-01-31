"""
Time-Series Forecasting Engine

Prophet-based PM2.5 prediction system with multi-variate regression
and WHO-compliant risk classification.

This module provides forecasting capabilities for air quality prediction
using Facebook's Prophet algorithm with custom regressors for meteorological
and traffic factors.

Dependencies:
    - prophet: Facebook's time-series forecasting library
    - pandas: Data manipulation and analysis
    - numpy: Numerical operations
    
Usage:
    forecaster = AirQualityForecaster()
    forecaster.train(historical_data)
    predictions = forecaster.predict(hours_ahead=12)
"""

import pandas as pd
import numpy as np
from prophet import Prophet
import pickle
import os
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings('ignore')

# Import AQI utilities
import sys
sys.path.append(os.path.dirname(os.path.dirname(__file__)))
from utils.aqi_utils import get_risk_category, calculate_aqi, get_risk_color


class AirQualityForecaster:
    """
    Time-series air quality forecasting using Facebook Prophet.
    
    Implements multi-variate regression forecasting for PM2.5 concentration
    predictions with automatic seasonality detection and confidence intervals.
    Includes WHO-based risk classification and human-readable explanations.
    
    Attributes:
        model_path (str): Path for model persistence
        model (Prophet): Trained Prophet model instance
        training_data (DataFrame): Historical data used for training
        last_training_time (datetime): Timestamp of last model training
    
    Example:
        >>> forecaster = AirQualityForecaster()
        >>> forecaster.train(historical_data)
        >>> forecast = forecaster.predict(hours_ahead=12)
    """
    
    def __init__(self, model_path='models/prophet_pm25.pkl'):
        """
        Initialize forecaster
        
        Args:
            model_path: Path to save/load trained model
        """
        self.model_path = model_path
        self.model = None
        self.training_data = None
        self.last_training_time = None
        
    def prepare_data(self, df, sensor_id=None):
        """
        Prepare data for Prophet (requires 'ds' and 'y' columns)
        
        Args:
            df: DataFrame with air quality data
            sensor_id: Optional sensor ID to filter by
            
        Returns:
            Prepared DataFrame for Prophet
        """
        # Filter by sensor if specified
        if sensor_id:
            df = df[df['sensor_id'] == sensor_id].copy()
        
        # Aggregate by hour (if multiple sensors)
        df_agg = df.groupby('timestamp').agg({
            'pm25': 'mean',
            'temperature': 'mean',
            'humidity': 'mean',
            'wind_speed': 'mean',
            'traffic_density': 'mean'
        }).reset_index()
        
        # Rename for Prophet
        prophet_df = pd.DataFrame({
            'ds': df_agg['timestamp'],
            'y': df_agg['pm25']
        })
        
        # Add regressors
        prophet_df['temperature'] = df_agg['temperature']
        prophet_df['humidity'] = df_agg['humidity']
        prophet_df['wind_speed'] = df_agg['wind_speed']
        prophet_df['traffic_density'] = df_agg['traffic_density']
        
        # Add temporal features
        prophet_df['hour'] = prophet_df['ds'].dt.hour
        prophet_df['day_of_week'] = prophet_df['ds'].dt.dayofweek
        prophet_df['is_weekend'] = prophet_df['day_of_week'].isin([5, 6]).astype(int)
        
        return prophet_df
    
    def train(self, historical_data, sensor_id=None):
        """
        Train Prophet model on historical data
        
        Args:
            historical_data: DataFrame with air quality data
            sensor_id: Optional sensor ID to filter by
            
        Returns:
            Training metrics
        """
        
        # Prepare data
        df = self.prepare_data(historical_data, sensor_id)
        self.training_data = df
        
        # Initialize Prophet with custom settings
        self.model = Prophet(
            daily_seasonality=True,
            weekly_seasonality=True,
            yearly_seasonality=False,
            changepoint_prior_scale=0.05,
            seasonality_prior_scale=10.0,
            interval_width=0.95
        )
        
        # Add regressors
        self.model.add_regressor('temperature')
        self.model.add_regressor('humidity')
        self.model.add_regressor('wind_speed')
        self.model.add_regressor('traffic_density')
        self.model.add_regressor('hour')
        self.model.add_regressor('is_weekend')
        
        # Fit model
        self.model.fit(df)
        
        # Save model
        os.makedirs(os.path.dirname(self.model_path), exist_ok=True)
        with open(self.model_path, 'wb') as f:
            pickle.dump(self.model, f)
        
        self.last_training_time = datetime.now()
        
        return {
            'training_samples': len(df),
            'training_time': self.last_training_time
        }
    
    def predict(self, hours_ahead=12, future_data=None):
        """
        Generate forecasts for the next N hours
        
        Args:
            hours_ahead: Number of hours to forecast
            future_data: Optional DataFrame with future regressor values
            
        Returns:
            DataFrame with predictions
        """
        if self.model is None:
            raise ValueError("Model not trained. Call train() first.")
        
        # Create future dataframe
        if self.training_data is not None:
            last_timestamp = self.training_data['ds'].max()
        else:
            # If loaded from file without training data, start from now
            last_timestamp = pd.Timestamp.now().floor('H')
            
        future_timestamps = [last_timestamp + timedelta(hours=i+1) for i in range(hours_ahead)]
        
        future = pd.DataFrame({'ds': future_timestamps})
        
        # Add regressor values
        if future_data is not None:
            # Use provided future data
            for col in ['temperature', 'humidity', 'wind_speed', 'traffic_density']:
                if col in future_data.columns:
                    future[col] = future_data[col].values[:hours_ahead]
        else:
            # Use recent averages as estimates
            if self.training_data is not None:
                for col in ['temperature', 'humidity', 'wind_speed', 'traffic_density']:
                    future[col] = self.training_data[col].tail(24).mean()
            else:
                # Fallback to defaults if no training data available
                defaults = {
                    'temperature': 25.0,
                    'humidity': 60.0,
                    'wind_speed': 10.0,
                    'traffic_density': 40.0
                }
                for col, val in defaults.items():
                    future[col] = val
        
        # Add temporal features
        future['hour'] = future['ds'].dt.hour
        future['day_of_week'] = future['ds'].dt.dayofweek
        future['is_weekend'] = future['day_of_week'].isin([5, 6]).astype(int)
        
        # Adjust traffic based on hour (realistic pattern)
        future['traffic_density'] = future.apply(
            lambda row: self._estimate_traffic(row['hour'], row['is_weekend']),
            axis=1
        )
        
        # Generate forecast
        forecast = self.model.predict(future)
        
        # Add risk classification
        forecast['pm25_predicted'] = forecast['yhat'].clip(lower=0)
        forecast['pm25_lower'] = forecast['yhat_lower'].clip(lower=0)
        forecast['pm25_upper'] = forecast['yhat_upper'].clip(lower=0)
        forecast['risk_category'] = forecast['pm25_predicted'].apply(get_risk_category)
        forecast['risk_color'] = forecast['risk_category'].apply(get_risk_color)
        forecast['aqi'] = forecast['pm25_predicted'].apply(calculate_aqi)
        
        # Add features for explainability
        forecast['temperature'] = future['temperature']
        forecast['humidity'] = future['humidity']
        forecast['wind_speed'] = future['wind_speed']
        forecast['traffic_density'] = future['traffic_density']
        forecast['hour'] = future['hour']
        forecast['is_weekend'] = future['is_weekend']
        
        return forecast[['ds', 'pm25_predicted', 'pm25_lower', 'pm25_upper', 
                        'aqi', 'risk_category', 'risk_color',
                        'temperature', 'humidity', 'wind_speed', 'traffic_density',
                        'hour', 'is_weekend']]
    
    def _estimate_traffic(self, hour, is_weekend):
        """
        Estimate traffic density based on hour and day type
        
        Args:
            hour: Hour of day (0-23)
            is_weekend: 1 if weekend, 0 otherwise
            
        Returns:
            Traffic density estimate (0-100)
        """
        base = 30
        
        # Rush hour patterns
        if 7 <= hour <= 10:  # Morning rush
            rush_mult = 2.5
        elif 17 <= hour <= 21:  # Evening rush
            rush_mult = 3.0
        elif 0 <= hour <= 5:  # Night
            rush_mult = 0.3
        else:
            rush_mult = 1.0
        
        # Weekend reduction
        weekend_mult = 0.6 if is_weekend else 1.0
        
        traffic = base * rush_mult * weekend_mult
        return np.clip(traffic, 0, 100)
    
    def generate_explanation(self, forecast_row):
        """
        Generate human-readable explanation for a forecast
        
        Args:
            forecast_row: Single row from forecast DataFrame
            
        Returns:
            Explanation string
        """
        pm25 = forecast_row['pm25_predicted']
        traffic = forecast_row['traffic_density']
        wind = forecast_row['wind_speed']
        hour = forecast_row['hour']
        is_weekend = forecast_row['is_weekend']
        temp = forecast_row['temperature']
        risk = forecast_row['risk_category']
        
        # Build explanation components
        explanations = []
        
        # Traffic analysis
        if traffic > 70:
            if 7 <= hour <= 10:
                explanations.append("peak morning traffic congestion")
            elif 17 <= hour <= 21:
                explanations.append("heavy evening rush hour traffic")
            else:
                explanations.append("elevated traffic levels")
        elif traffic < 30:
            explanations.append("minimal traffic activity")
        
        # Wind analysis
        if wind < 5:
            explanations.append("stagnant wind conditions limiting pollutant dispersion")
        elif wind > 15:
            explanations.append("strong winds aiding pollutant dispersion")
        
        # Temperature factor
        if temp > 32:
            explanations.append("high temperatures increasing ground-level ozone formation")
        
        # Temporal patterns
        if is_weekend:
            explanations.append("weekend period with reduced industrial emissions")
        
        # Construct final explanation
        if len(explanations) == 0:
            return f"PM2.5 levels are expected to be {risk.lower()} with typical urban conditions."
        
        # Determine severity descriptor
        if pm25 > 150:
            severity = "significantly elevated"
        elif pm25 > 100:
            severity = "elevated"
        elif pm25 > 50:
            severity = "moderately elevated"
        else:
            severity = "within acceptable limits"
        
        explanation = f"Air quality is {severity} due to "
        
        if len(explanations) == 1:
            explanation += explanations[0]
        elif len(explanations) == 2:
            explanation += f"{explanations[0]} combined with {explanations[1]}"
        else:
            explanation += ", ".join(explanations[:-1]) + f", and {explanations[-1]}"
        
        explanation += "."
        
        # Add health advisory trigger
        if risk in ["Unhealthy", "Very Unhealthy", "Hazardous"]:
            explanation += " Sensitive groups should limit outdoor exposure."
        elif risk == "Unhealthy for Sensitive Groups":
            explanation += " Sensitive individuals should consider reducing prolonged outdoor activities."
        
        return explanation
    
    def load_model(self):
        """
        Loads a previously trained and persisted model from disk.
        
        Returns:
            bool: True if model loaded successfully, False otherwise
        """
        if os.path.exists(self.model_path):
            with open(self.model_path, 'rb') as f:
                self.model = pickle.load(f)
            return True
        else:
            return False


def get_historical_context(df, hours=24):
    """
    Get recent historical data for context in visualizations
    
    Args:
        df: Historical data DataFrame
        hours: Number of recent hours to retrieve
        
    Returns:
        DataFrame with recent data
    """
    df = df.copy()
    df = df.sort_values('timestamp')
    recent = df.tail(hours).copy()
    
    recent['pm25_predicted'] = recent['pm25']
    recent['risk_category'] = recent['pm25'].apply(get_risk_category)
    recent['risk_color'] = recent['risk_category'].apply(get_risk_color)
    recent['aqi'] = recent['pm25'].apply(calculate_aqi)
    
    return recent[['timestamp', 'pm25_predicted', 'risk_category', 'risk_color', 'aqi']]


if __name__ == "__main__":
    """
    Test harness for forecasting engine.
    """
    # Load historical data
    import pandas as pd
    df = pd.read_csv('data/air_quality_data.csv')
    df['timestamp'] = pd.to_datetime(df['timestamp'])
    
    # Initialize and train forecaster
    forecaster = AirQualityForecaster()
    forecaster.train(df)
    
    # Generate 12-hour forecast
    forecast = forecaster.predict(hours_ahead=12)
    
    print("\n12-Hour Forecast:")
    print(forecast[['ds', 'pm25_predicted', 'aqi', 'risk_category']].to_string())
    
    print("\nSample Explanations:")
    for idx in [0, 6, 11]:
        row = forecast.iloc[idx]
        print(f"\n{row['ds'].strftime('%I:%M %p')} - {row['risk_category']}:")
        print(f"  {forecaster.generate_explanation(row)}")
