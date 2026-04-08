"""
3D Height Estimation Module
Uses shadow analysis and DEM data for building height estimation
"""

import math
from datetime import datetime
from typing import Dict, Tuple, Optional

class HeightEstimator:
    """
    Estimate building heights from satellite imagery using various techniques:
    1. Shadow Analysis
    2. Sun Angle Calculation
    3. Stereo Imagery (future)
    """
    
    def __init__(self):
        # Average sun elevation angles for different times (in degrees)
        # This is simplified - real calculation needs date/time/location
        self.sun_angles = {
            'morning': 30,    # 6-9 AM
            'midday': 75,     # 11 AM - 1 PM  
            'afternoon': 45,   # 2-5 PM
            'evening': 20     # 5-7 PM
        }
    
    def calculate_sun_elevation(self, latitude: float, longitude: float, 
                               date: datetime = None) -> float:
        """
        Calculate approximate sun elevation angle
        Uses simplified solar declination formula
        """
        if date is None:
            date = datetime.now()
        
        # Day of year
        day_of_year = date.timetuple().tm_yday
        
        # Solar declination (approximate)
        declination = 23.45 * math.sin(math.radians(360/365 * (day_of_year - 81)))
        
        # Hour angle (assuming noon = 0)
        hour = date.hour
        hour_angle = 15 * (hour - 12)  # degrees
        
        # Latitude in radians
        lat_rad = math.radians(latitude)
        dec_rad = math.radians(declination)
        
        # Sun elevation formula
        sin_elevation = (math.sin(lat_rad) * math.sin(dec_rad) + 
                       math.cos(lat_rad) * math.cos(dec_rad) * math.cos(math.radians(hour_angle)))
        
        elevation = math.degrees(math.asin(sin_elevation))
        return max(elevation, 0)  # Can't be negative
    
    def estimate_height_from_shadow(self, shadow_length_pixels: float,
                                   pixel_to_meter_ratio: float,
                                   sun_elevation: float) -> float:
        """
        Estimate building height from shadow length
        
        Formula: Height = Shadow Length × tan(Sun Elevation)
        
        Args:
            shadow_length_pixels: Length of shadow in pixels
            pixel_to_meter_ratio: Conversion factor (pixels to meters)
            sun_elevation: Sun elevation angle in degrees
            
        Returns:
            Estimated height in meters
        """
        if sun_elevation <= 0:
            return 0
        
        shadow_length_meters = shadow_length_pixels * pixel_to_meter_ratio
        height = shadow_length_meters * math.tan(math.radians(sun_elevation))
        
        return round(height, 2)
    
    def get_pixel_resolution(self, satellite_type: str, altitude: float = None) -> float:
        """
        Get approximate pixel resolution for different satellite sources
        Returns: meters per pixel
        """
        resolutions = {
            'sentinel2': 10.0,      # 10m
            'landsat8': 30.0,       # 30m
            'google': 0.5,           # ~0.5m (high res)
            'bhuvan': 2.0,          # ~2m
            'modis': 250.0,         # 250m
            'stereo': 1.0           # 1m (stereo)
        }
        
        return resolutions.get(satellite_type.lower(), 10.0)
    
    def analyze_building_height(self, building_coords: Dict, 
                               image_metadata: Dict = None) -> Dict:
        """
        Main function to analyze and estimate building height
        
        Args:
            building_coords: Building corner coordinates
            image_metadata: Optional metadata about the image
            
        Returns:
            Dictionary with height estimation and confidence
        """
        latitude = building_coords.get('latitude', 0)
        longitude = building_coords.get('longitude', 0)
        
        # Calculate sun elevation for this location
        sun_elevation = self.calculate_sun_elevation(latitude, longitude)
        
        # Get pixel resolution
        satellite_type = image_metadata.get('satellite_type', 'google') if image_metadata else 'google'
        pixel_resolution = self.get_pixel_resolution(satellite_type)
        
        # Estimate shadow length from building footprint
        # (In real implementation, this would be extracted from image analysis)
        shadow_length = building_coords.get('shadow_length_pixels', 0)
        
        if shadow_length > 0:
            estimated_height = self.estimate_height_from_shadow(
                shadow_length, 
                pixel_resolution, 
                sun_elevation
            )
            
            confidence = 'medium'
            if pixel_resolution < 2:
                confidence = 'high'
            elif pixel_resolution > 20:
                confidence = 'low'
            
            return {
                'estimated_height_meters': estimated_height,
                'sun_elevation_degrees': round(sun_elevation, 1),
                'pixel_resolution_meters': pixel_resolution,
                'confidence': confidence,
                'method': 'shadow_analysis',
                'limitations': 'Accuracy depends on shadow visibility and image resolution'
            }
        
        return {
            'estimated_height_meters': 0,
            'sun_elevation_degrees': round(sun_elevation, 1),
            'pixel_resolution_meters': pixel_resolution,
            'confidence': 'unknown',
            'method': 'shadow_analysis',
            'error': 'No shadow data available'
        }
    
    def get_3d_coordinates(self, building_coords: Dict, height: float) -> Dict:
        """
        Convert 2D coordinates to 3D coordinates
        Returns corner points with height
        """
        corners = building_coords.get('corners', [])
        
        if not corners:
            return {'error': 'No corner coordinates provided'}
        
        # Add height to all corners (simplified - assumes flat roof)
        height_3d = height if height > 0 else 5.0  # Default 5m if unknown
        
        return {
            'corners_2d': corners,
            'corners_3d': [
                {
                    'x': c['x'],
                    'y': c['y'], 
                    'z': height_3d
                }
                for c in corners
            ],
            'height': height_3d,
            'volume_approx': height_3d * self._calculate_area(corners)
        }
    
    def _calculate_area(self, corners: list) -> float:
        """Calculate approximate area from corner points"""
        if len(corners) < 3:
            return 0
        
        # Simple polygon area using shoelace formula
        n = len(corners)
        area = 0
        for i in range(n):
            j = (i + 1) % n
            area += corners[i].get('x', 0) * corners[j].get('y', 0)
            area -= corners[j].get('x', 0) * corners[i].get('y', 0)
        
        return abs(area) / 2


# Global instance
height_estimator = HeightEstimator()
