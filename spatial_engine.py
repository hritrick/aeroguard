"""
Spatial Interpolation & Heatmap Visualization

IDW-based pollution surface estimation for incomplete sensor coverage.
Generates interactive Folium heatmaps with WHO risk zone coloring.

This module implements Inverse Distance Weighting (IDW) for spatial interpolation
of PM2.5 concentration values across geographic regions with sparse sensor coverage.

Classes:
    SpatialInterpolator: IDW implementation with Haversine distance calculation
    HeatmapGenerator: Folium map creation and styling engine
    
Usage:
    interpolator = SpatialInterpolator()
    result = interpolator.interpolate_grid(sensor_data, resolution=50)
    
    heatmap_gen = HeatmapGenerator(center_lat, center_lon)
    map_obj = heatmap_gen.generate_heatmap(sensor_data)
"""

import numpy as np
import pandas as pd
import folium
from folium import plugins
from scipy.spatial import distance
from utils.aqi_utils import get_risk_category, get_risk_color


class SpatialInterpolator:
    """
    Inverse Distance Weighting (IDW) spatial interpolation engine.
    
    Implements geographic distance-weighted averaging for pollution surface
    estimation. Uses Haversine formula for accurate geographic distance
    calculations on the Earth's surface.
    
    Attributes:
        power (int): IDW power parameter controlling distance weight decay
    
    Example:
        >>> interpolator = SpatialInterpolator(power=2)
        >>> result = interpolator.interpolate_grid(sensor_data, resolution=50)
    """
    
    def __init__(self, power=2):
        """
        Initialize spatial interpolator
        
        Args:
            power: IDW power parameter (default: 2)
        """
        self.power = power
        
    def generate_grid(self, sensor_locations, resolution=50, margin=0.1):
        """
        Generate interpolation grid covering sensor locations
        
        Args:
            sensor_locations: DataFrame with latitude, longitude
            resolution: Grid resolution (NxN)
            margin: Percentage margin around bounding box (0.1 = 10%)
            
        Returns:
            Tuple of (lat_grid, lon_grid, grid_points)
        """
        # Get bounding box
        lat_min = sensor_locations['latitude'].min()
        lat_max = sensor_locations['latitude'].max()
        lon_min = sensor_locations['longitude'].min()
        lon_max = sensor_locations['longitude'].max()
        
        # Add margin
        lat_range = lat_max - lat_min
        lon_range = lon_max - lon_min
        
        lat_min -= lat_range * margin
        lat_max += lat_range * margin
        lon_min -= lon_range * margin
        lon_max += lon_range * margin
        
        # Generate grid
        lat_grid = np.linspace(lat_min, lat_max, resolution)
        lon_grid = np.linspace(lon_min, lon_max, resolution)
        
        # Create meshgrid
        lon_mesh, lat_mesh = np.meshgrid(lon_grid, lat_grid)
        
        # Flatten for easier processing
        grid_points = np.column_stack([lat_mesh.ravel(), lon_mesh.ravel()])
        
        return lat_mesh, lon_mesh, grid_points
    
    def haversine_distance(self, point1, point2):
        """
        Calculate Haversine distance between two lat/lon points
        
        Args:
            point1: (lat, lon) tuple
            point2: (lat, lon) tuple
            
        Returns:
            Distance in kilometers
        """
        lat1, lon1 = np.radians(point1)
        lat2, lon2 = np.radians(point2)
        
        dlat = lat2 - lat1
        dlon = lon2 - lon1
        
        a = np.sin(dlat/2)**2 + np.cos(lat1) * np.cos(lat2) * np.sin(dlon/2)**2
        c = 2 * np.arcsin(np.sqrt(a))
        
        # Earth radius in kilometers
        r = 6371
        
        return c * r
    
    def interpolate_idw(self, sensor_data, grid_points, value_column='pm25'):
        """
        Perform IDW interpolation for grid points
        
        Args:
            sensor_data: DataFrame with latitude, longitude, and value column
            grid_points: Array of (lat, lon) points to interpolate
            value_column: Column name for values to interpolate
            
        Returns:
            Array of interpolated values for each grid point
        """
        # Extract sensor locations and values
        sensor_coords = sensor_data[['latitude', 'longitude']].values
        sensor_values = sensor_data[value_column].values
        
        interpolated_values = np.zeros(len(grid_points))
        
        for i, grid_point in enumerate(grid_points):
            # Calculate distances to all sensors
            distances = np.array([
                self.haversine_distance(grid_point, sensor_coord)
                for sensor_coord in sensor_coords
            ])
            
            # Avoid division by zero (if grid point coincides with sensor)
            distances[distances == 0] = 1e-10
            
            # Calculate IDW weights
            weights = 1 / (distances ** self.power)
            
            # Weighted average
            interpolated_values[i] = np.sum(weights * sensor_values) / np.sum(weights)
        
        return interpolated_values
    
    def interpolate_grid(self, sensor_data, resolution=50, value_column='pm25'):
        """
        Complete interpolation pipeline
        
        Args:
            sensor_data: DataFrame with sensor locations and values
            resolution: Grid resolution
            value_column: Column to interpolate
            
        Returns:
            Dict with lat_mesh, lon_mesh, and interpolated values
        """
        # Generate grid
        lat_mesh, lon_mesh, grid_points = self.generate_grid(
            sensor_data, 
            resolution=resolution
        )
        
        # Perform interpolation
        values = self.interpolate_idw(sensor_data, grid_points, value_column)
        
        # Reshape to grid
        values_mesh = values.reshape(lat_mesh.shape)
        
        return {
            'lat_mesh': lat_mesh,
            'lon_mesh': lon_mesh,
            'values_mesh': values_mesh,
            'grid_points': grid_points,
            'interpolated_values': values
        }


class HeatmapGenerator:
    """
    Interactive Folium heatmap generation with WHO-compliant color coding.
    
    Renders geographic air quality data as interactive web maps with
    spatial interpolation overlays, sensor markers, and risk category legends.
    
    Attributes:
        center_lat (float): Map center latitude coordinate
        center_lon (float): Map center longitude coordinate  
        zoom_start (int): Initial map zoom level
        
    Example:
        >>> gen = HeatmapGenerator(19.0760, 72.8777, zoom_start=12)
        >>> map_obj = gen.generate_heatmap(sensor_data, resolution=50)
    """
    
    def __init__(self, center_lat=19.0760, center_lon=72.8777, zoom_start=12):
        """
        Initialize heatmap generator
        
        Args:
            center_lat: Map center latitude
            center_lon: Map center longitude
            zoom_start: Initial zoom level
        """
        self.center_lat = center_lat
        self.center_lon = center_lon
        self.zoom_start = zoom_start
    
    def create_base_map(self):
        """
        Create base Folium map
        
        Returns:
            Folium Map object
        """
        m = folium.Map(
            location=[self.center_lat, self.center_lon],
            zoom_start=self.zoom_start,
            tiles='OpenStreetMap',
            control_scale=True
        )
        
        return m
    
    def get_color_from_pm25(self, pm25):
        """
        Get hex color based on PM2.5 value (WHO standards)
        
        Args:
            pm25: PM2.5 concentration
            
        Returns:
            Hex color code
        """
        risk_category = get_risk_category(pm25)
        return get_risk_color(risk_category)
    
    def add_heatmap_layer(self, folium_map, interpolation_result, opacity=0.6):
        """
        Add heatmap overlay to Folium map
        
        Args:
            folium_map: Folium Map object
            interpolation_result: Dict from SpatialInterpolator
            opacity: Heatmap opacity (0-1)
            
        Returns:
            Modified Folium Map
        """
        lat_mesh = interpolation_result['lat_mesh']
        lon_mesh = interpolation_result['lon_mesh']
        values_mesh = interpolation_result['values_mesh']
        
        # Create heatmap data with colors
        for i in range(lat_mesh.shape[0]):
            for j in range(lat_mesh.shape[1]):
                lat = lat_mesh[i, j]
                lon = lon_mesh[i, j]
                pm25 = values_mesh[i, j]
                color = self.get_color_from_pm25(pm25)
                risk = get_risk_category(pm25)
                
                # Add small circle for each grid point
                folium.CircleMarker(
                    location=[lat, lon],
                    radius=8,
                    color=color,
                    fill=True,
                    fillColor=color,
                    fillOpacity=opacity,
                    opacity=0,  # No border
                    popup=f"PM2.5: {pm25:.1f} µg/m³<br>Risk: {risk}",
                    tooltip=f"{pm25:.1f} µg/m³"
                ).add_to(folium_map)
        
        return folium_map
    
    def add_sensor_markers(self, folium_map, sensor_data):
        """
        Add sensor location markers to map
        
        Args:
            folium_map: Folium Map object
            sensor_data: DataFrame with sensor info
            
        Returns:
            Modified Folium Map
        """
        # Get latest data for each sensor
        latest_data = sensor_data.groupby('sensor_id').last().reset_index()
        
        for _, sensor in latest_data.iterrows():
            pm25 = sensor['pm25']
            risk = get_risk_category(pm25)
            color = get_risk_color(risk)
            
            # Popup content
            popup_html = f"""
            <div style="font-family: Arial; font-size: 12px;">
                <b>{sensor['location_name']}</b><br>
                <b>Type:</b> {sensor['location_type']}<br>
                <b>PM2.5:</b> {pm25:.1f} µg/m³<br>
                <b>PM10:</b> {sensor['pm10']:.1f} µg/m³<br>
                <b>Risk:</b> <span style="color: {color};">{risk}</span><br>
                <b>Temperature:</b> {sensor['temperature']:.1f}°C<br>
                <b>Wind:</b> {sensor['wind_speed']:.1f} km/h<br>
                <b>Traffic:</b> {sensor['traffic_density']:.0f}/100
            </div>
            """
            
            folium.CircleMarker(
                location=[sensor['latitude'], sensor['longitude']],
                radius=12,
                color='white',
                weight=3,
                fill=True,
                fillColor=color,
                fillOpacity=0.9,
                popup=folium.Popup(popup_html, max_width=300),
                tooltip=f"{sensor['sensor_id']}: {pm25:.1f} µg/m³"
            ).add_to(folium_map)
        
        return folium_map
    
    def add_legend(self, folium_map):
        """
        Add WHO risk category legend to map
        
        Args:
            folium_map: Folium Map object
            
        Returns:
            Modified Folium Map
        """
        legend_html = '''
        <div style="
            position: fixed; 
            bottom: 50px; 
            right: 50px; 
            width: 200px; 
            background-color: white; 
            border: 2px solid grey; 
            border-radius: 5px;
            z-index: 9999; 
            font-size: 12px;
            padding: 10px;
            font-family: Arial;
        ">
            <p style="margin: 0; font-weight: bold; text-align: center;">WHO Risk Categories</p>
            <hr style="margin: 5px 0;">
            <p style="margin: 2px;"><span style="background-color: #00E400; width: 12px; height: 12px; display: inline-block; border-radius: 50%; margin-right: 5px;"></span> Good (0-50)</p>
            <p style="margin: 2px;"><span style="background-color: #FFFF00; width: 12px; height: 12px; display: inline-block; border-radius: 50%; margin-right: 5px;"></span> Moderate (51-100)</p>
            <p style="margin: 2px;"><span style="background-color: #FF7E00; width: 12px; height: 12px; display: inline-block; border-radius: 50%; margin-right: 5px;"></span> Unhealthy (S) (101-150)</p>
            <p style="margin: 2px;"><span style="background-color: #FF0000; width: 12px; height: 12px; display: inline-block; border-radius: 50%; margin-right: 5px; border: 1px solid white;"></span> Unhealthy (151-200)</p>
            <p style="margin: 2px;"><span style="background-color: #8F3F97; width: 12px; height: 12px; display: inline-block; border-radius: 50%; margin-right: 5px; border: 1px solid white;"></span> Very Unhealthy (201-300)</p>
            <p style="margin: 2px;"><span style="background-color: #7E0023; width: 12px; height: 12px; display: inline-block; border-radius: 50%; margin-right: 5px; border: 1px solid white;"></span> Hazardous (300+)</p>
        </div>
        '''
        
        folium_map.get_root().html.add_child(folium.Element(legend_html))
        
        return folium_map
    
    def generate_heatmap(self, sensor_data, resolution=50, show_sensors=True, show_legend=True):
        """
        Complete heatmap generation pipeline
        
        Args:
            sensor_data: DataFrame with sensor locations and PM2.5 values
            resolution: Grid resolution for interpolation
            show_sensors: Whether to show sensor markers
            show_legend: Whether to show risk category legend
            
        Returns:
            Folium Map object
        """
        # Create interpolator
        interpolator = SpatialInterpolator(power=2)
        
        # Perform interpolation
        interpolation_result = interpolator.interpolate_grid(
            sensor_data, 
            resolution=resolution,
            value_column='pm25'
        )
        
        # Create base map
        folium_map = self.create_base_map()
        
        # Add heatmap layer
        folium_map = self.add_heatmap_layer(folium_map, interpolation_result)
        
        # Add sensor markers
        if show_sensors:
            folium_map = self.add_sensor_markers(folium_map, sensor_data)
        
        # Add legend
        if show_legend:
            folium_map = self.add_legend(folium_map)
        
        return folium_map


if __name__ == "__main__":
    """
    Test harness for spatial interpolation and heatmap generation.
    """
    # Load data
    import pandas as pd
    df = pd.read_csv('data/air_quality_data.csv')
    df['timestamp'] = pd.to_datetime(df['timestamp'])
    
    # Get latest data
    latest = df.groupby('sensor_id').last().reset_index()
    
    print(f"\nSensors: {len(latest)}")
    print(f"PM2.5 range: {latest['pm25'].min():.1f} - {latest['pm25'].max():.1f} µg/m³")
    
    # Test interpolation
    interpolator = SpatialInterpolator(power=2)
    result = interpolator.interpolate_grid(latest, resolution=50)
    
    print(f"\nInterpolation complete")
    print(f"Grid size: {result['lat_mesh'].shape}")
    print(f"Value range: {result['values_mesh'].min():.1f} - {result['values_mesh'].max():.1f} µg/m³")
    
    # Generate heatmap
    print("\nGenerating heatmap...")
    center_lat = latest['latitude'].mean()
    center_lon = latest['longitude'].mean()
    
    heatmap_gen = HeatmapGenerator(center_lat, center_lon)
    folium_map = heatmap_gen.generate_heatmap(latest, resolution=50)
    
    # Save map
    folium_map.save('test_heatmap.html')
    print("Heatmap saved to test_heatmap.html")
