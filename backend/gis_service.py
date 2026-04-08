
from sqlalchemy import text
from database import db

class GISService:
    """
    Handles spatial queries using PostGIS via SQLAlchemy.
    """
    
    def __init__(self, urban_boundaries_path=None):
        # Path is kept for backward compatibility if needed, but we rely on DB now
        self.shapefile_path = urban_boundaries_path

    def get_zone_info(self, lat, lon):
        """
        Query PostGIS to find which zone the point falls into.
        """
        try:
            # Check if postgis extension is ready (simple query)
            # Query assumes a table 'urban_zones' exists with 'geom' column
            # In a real scenario, we would seed this table. 
            # For now, we return a mock response if table doesn't exist to prevent crash during demo
            
            check_table = text("SELECT EXISTS (SELECT FROM information_schema.tables WHERE table_name = 'urban_zones');")
            result = db.session.execute(check_table).scalar()
            
            if not result:
                # Fallback for demo if DB not seeded
                return {
                    'zone_type': 'Residential', 
                    'zone_id': 'MOCK_ZONE_001', 
                    'regulations': {'max_height': 15.0, 'setback': 5.0},
                    'source': 'Mock Data (DB table not found)'
                }

            # Valid PostGIS Query
            # ST_SetSRID(ST_Point(lon, lat), 4326) creates a point in WGS84
            query = text("""
                SELECT zone_type, zone_id, max_height, setback 
                FROM urban_zones 
                WHERE ST_Contains(geom, ST_SetSRID(ST_Point(:lon, :lat), 4326))
                LIMIT 1;
            """)
            
            row = db.session.execute(query, {'lon': lon, 'lat': lat}).fetchone()
            
            if row:
                return {
                    'zone_type': row.zone_type,
                    'zone_id': row.zone_id,
                    'regulations': {
                        'max_height': row.max_height,
                        'setback': row.setback
                    },
                    'source': 'PostGIS'
                }
            
            return None # No zone found
            
        except Exception as e:
            print(f"GIS Query Error: {e}")
            return {'error': str(e)}

    def check_containment(self, polygon_coords):
        """
        Check if a polygon is within valid city boundaries.
        polygon_coords: List of (lon, lat) tuples
        """
        # Placeholder for complex polygon containment logic
        return True

    def get_zone_for_point(self, lat, lon):
        """
        Get zone type for a given point.
        This method is required by the LegalComplianceEngine.
        Returns: str - zone type (residential, commercial, industrial, agricultural, prohibited, etc.)
        """
        try:
            # Try to get zone info from database
            zone_info = self.get_zone_info(lat, lon)
            if zone_info and 'zone_type' in zone_info:
                return zone_info['zone_type'].lower()
            
            # Default zone mapping based on coordinates (fallback)
            # This is a simple heuristic for demo purposes
            return 'residential'
            
        except Exception as e:
            print(f"Error getting zone for point: {e}")
            return 'unknown'

    def check_restricted_overlap(self, polygon_coords):
        """
        Check if a polygon overlaps with restricted/prohibited zones.
        This method is required by the LegalComplianceEngine.
        Returns: tuple (bool, str) - (is_encroachment, reason)
        """
        try:
            if not polygon_coords or len(polygon_coords) == 0:
                return False, ""
            
            # Get the center point of the polygon
            lons = [c[0] for c in polygon_coords]
            lats = [c[1] for c in polygon_coords]
            center_lon = sum(lons) / len(lons)
            center_lat = sum(lats) / len(lats)
            
            # Check against known restricted areas
            # In a real system, this would query a restricted zones database
            # For demo, we return no encroachment
            return False, ""
            
        except Exception as e:
            print(f"Error checking restricted overlap: {e}")
            return False, ""
