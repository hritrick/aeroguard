"""
AeroGuard - Synthetic Air Quality Data Generator
Generates realistic hourly air quality data with spatial and temporal patterns
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import os

# Set random seed for reproducibility
np.random.seed(42)


class AirQualityDataGenerator:
    """Generate synthetic air quality data with realistic patterns"""
    
    def __init__(self, city_center=(19.0760, 72.8777), city_name="Mumbai"):
        """
        Initialize data generator
        
        Args:
            city_center: Tuple of (latitude, longitude) for city center
            city_name: Name of the city
        """
        self.city_center = city_center
        self.city_name = city_name
        self.sensor_locations = self._generate_sensor_locations()
        
    def _generate_sensor_locations(self, num_sensors=8):
        """
        Generate virtual sensor locations around city center
        
        Args:
            num_sensors: Number of sensor locations to generate
            
        Returns:
            List of dictionaries with sensor metadata
        """
        locations = []
        location_types = ['Industrial', 'Residential', 'Commercial', 'Highway', 
                         'Park', 'Suburban', 'City Center', 'Coastal']
        
        for i in range(num_sensors):
            # Generate coordinates within ~10km radius
            lat_offset = np.random.uniform(-0.09, 0.09)  # ~10km
            lon_offset = np.random.uniform(-0.09, 0.09)
            
            location = {
                'sensor_id': f'SENSOR_{i+1:03d}',
                'latitude': self.city_center[0] + lat_offset,
                'longitude': self.city_center[1] + lon_offset,
                'location_type': location_types[i],
                'name': f'{self.city_name} - {location_types[i]}'
            }
            locations.append(location)
            
        return locations
    
    def _generate_base_patterns(self, hours):
        """
        Generate base temporal patterns for pollution
        
        Args:
            hours: Number of hours to generate
            
        Returns:
            Dictionary of base patterns
        """
        time_array = np.arange(hours)
        
        # Daily pattern (peaks during rush hours: 8-10 AM, 6-9 PM)
        daily_pattern = np.sin(2 * np.pi * time_array / 24) * 0.3
        morning_rush = np.exp(-((time_array % 24 - 9) ** 2) / 8) * 0.4
        evening_rush = np.exp(-((time_array % 24 - 19) ** 2) / 8) * 0.5
        
        # Weekly pattern (lower on weekends)
        weekly_pattern = np.array([0.9 if (i // 24) % 7 in [5, 6] else 1.0 
                                  for i in range(hours)])
        
        # Random variations
        random_noise = np.random.normal(0, 0.1, hours)
        
        return {
            'daily': daily_pattern,
            'morning_rush': morning_rush,
            'evening_rush': evening_rush,
            'weekly': weekly_pattern,
            'noise': random_noise
        }
    
    def _generate_meteorological_data(self, hours):
        """
        Generate realistic meteorological parameters
        
        Args:
            hours: Number of hours to generate
            
        Returns:
            Dictionary with meteorological data
        """
        # Temperature: 20-35°C with diurnal variation
        base_temp = 27.5
        temp_variation = 7.5 * np.sin(2 * np.pi * np.arange(hours) / 24 - np.pi/2)
        temperature = base_temp + temp_variation + np.random.normal(0, 2, hours)
        temperature = np.clip(temperature, 20, 38)
        
        # Humidity: 40-90% (inverse to temperature)
        humidity = 70 - (temperature - 27.5) * 2 + np.random.normal(0, 5, hours)
        humidity = np.clip(humidity, 35, 95)
        
        # Wind Speed: 0-25 km/h
        wind_speed = np.abs(np.random.gamma(2, 3, hours))
        wind_speed = np.clip(wind_speed, 0, 25)
        
        return {
            'temperature': temperature,
            'humidity': humidity,
            'wind_speed': wind_speed
        }
    
    def _calculate_traffic_density(self, hour_of_day, day_of_week):
        """
        Calculate traffic density based on time
        
        Args:
            hour_of_day: Hour (0-23)
            day_of_week: Day (0=Monday, 6=Sunday)
            
        Returns:
            Traffic density score (0-100)
        """
        # Base traffic
        base = 30
        
        # Rush hour multipliers
        if 7 <= hour_of_day <= 10:  # Morning rush
            rush_mult = 2.5
        elif 17 <= hour_of_day <= 21:  # Evening rush
            rush_mult = 3.0
        elif 0 <= hour_of_day <= 5:  # Night
            rush_mult = 0.3
        else:
            rush_mult = 1.0
        
        # Weekend reduction
        weekend_mult = 0.6 if day_of_week in [5, 6] else 1.0
        
        traffic = base * rush_mult * weekend_mult + np.random.normal(0, 5)
        return np.clip(traffic, 0, 100)
    
    def generate_sensor_data(self, sensor_info, days=30):
        """
        Generate air quality data for a specific sensor
        
        Args:
            sensor_info: Dictionary with sensor metadata
            days: Number of days of historical data
            
        Returns:
            DataFrame with hourly measurements
        """
        hours = days * 24
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days)
        
        # Generate timestamps
        timestamps = [start_date + timedelta(hours=i) for i in range(hours)]
        
        # Get base patterns
        patterns = self._generate_base_patterns(hours)
        meteo = self._generate_meteorological_data(hours)
        
        # Location-specific pollution baseline
        location_baselines = {
            'Industrial': 120,
            'Highway': 100,
            'City Center': 90,
            'Commercial': 80,
            'Residential': 70,
            'Suburban': 50,
            'Coastal': 45,
            'Park': 40
        }
        
        base_pm25 = location_baselines.get(sensor_info['location_type'], 70)
        
        # Calculate traffic density for each hour
        traffic_density = np.array([
            self._calculate_traffic_density(ts.hour, ts.weekday())
            for ts in timestamps
        ])
        
        # PM2.5: Influenced by traffic, wind, and patterns
        pm25 = base_pm25 * (
            1.0 +
            patterns['daily'] +
            patterns['morning_rush'] +
            patterns['evening_rush'] +
            patterns['noise']
        ) * patterns['weekly']
        
        # Add traffic influence
        pm25 += traffic_density * 0.5
        
        # Add wind dispersion (higher wind = lower pollution)
        pm25 *= (1 - meteo['wind_speed'] / 50)
        
        # Ensure realistic range
        pm25 = np.clip(pm25, 10, 300)
        
        # PM10: Typically 1.5-2x PM2.5
        pm10 = pm25 * np.random.uniform(1.5, 2.0, hours)
        pm10 = np.clip(pm10, 15, 500)
        
        # Create DataFrame
        data = pd.DataFrame({
            'timestamp': timestamps,
            'sensor_id': sensor_info['sensor_id'],
            'location_name': sensor_info['name'],
            'location_type': sensor_info['location_type'],
            'latitude': sensor_info['latitude'],
            'longitude': sensor_info['longitude'],
            'pm25': pm25.round(2),
            'pm10': pm10.round(2),
            'temperature': meteo['temperature'].round(1),
            'humidity': meteo['humidity'].round(1),
            'wind_speed': meteo['wind_speed'].round(1),
            'traffic_density': traffic_density.round(1)
        })
        
        return data
    
    def generate_all_sensors(self, days=30, output_file='data/air_quality_data.csv'):
        """
        Generate data for all sensors and save to CSV
        
        Args:
            days: Number of days of historical data
            output_file: Path to output CSV file
            
        Returns:
            Combined DataFrame with all sensor data
        """
        print(f"🌍 Generating synthetic air quality data for {self.city_name}...")
        print(f"📍 Number of sensors: {len(self.sensor_locations)}")
        print(f"📅 Time period: {days} days ({days * 24} hours)")
        
        all_data = []
        
        for i, sensor in enumerate(self.sensor_locations, 1):
            print(f"   ⚙️  Generating data for {sensor['sensor_id']} ({sensor['location_type']})...")
            sensor_data = self.generate_sensor_data(sensor, days)
            all_data.append(sensor_data)
        
        # Combine all sensor data
        combined_data = pd.concat(all_data, ignore_index=True)
        combined_data = combined_data.sort_values('timestamp').reset_index(drop=True)
        
        # Ensure data directory exists
        os.makedirs(os.path.dirname(output_file), exist_ok=True)
        
        # Save to CSV
        combined_data.to_csv(output_file, index=False)
        
        print(f"\n✅ Data generation complete!")
        print(f"📊 Total records: {len(combined_data):,}")
        print(f"💾 Saved to: {output_file}")
        print(f"\n📈 Data Summary:")
        print(f"   PM2.5 range: {combined_data['pm25'].min():.1f} - {combined_data['pm25'].max():.1f} µg/m³")
        print(f"   PM10 range: {combined_data['pm10'].min():.1f} - {combined_data['pm10'].max():.1f} µg/m³")
        print(f"   Temperature range: {combined_data['temperature'].min():.1f} - {combined_data['temperature'].max():.1f} °C")
        
        return combined_data


if __name__ == "__main__":
    # Generate data for Mumbai
    generator = AirQualityDataGenerator(
        city_center=(19.0760, 72.8777),
        city_name="Mumbai"
    )
    
    # Generate 30 days of hourly data
    data = generator.generate_all_sensors(days=30)
    
    print("\n🎯 Sample data (first 5 rows):")
    print(data.head())
