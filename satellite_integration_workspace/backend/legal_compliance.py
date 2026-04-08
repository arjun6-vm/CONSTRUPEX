"""
Enhanced Legal Compliance Detection System for Construction Projects

This module provides comprehensive legal compliance analysis for construction projects,
including zoning validation, permit verification, boundary checking, and environmental assessment.
"""

import json
import os
from datetime import datetime
from typing import Dict, List, Tuple, Optional
import math
import pyproj
from shapely.geometry import Polygon
from shapely.ops import transform
import functools

class LegalComplianceEngine:
    """Enhanced legal compliance detection engine for construction projects"""

    def __init__(self):
        # Zoning regulations database (could be loaded from external source)
        self.zoning_rules = {
            'residential': {
                'max_height': 15,  # meters
                'max_density': 0.6,  # floor area ratio
                'setback_front': 6,  # meters
                'setback_sides': 3,  # meters
                'setback_rear': 6,   # meters
                'permitted_uses': ['single_family', 'duplex', 'townhouse', 'apartment', 'condo'],
                'max_floors': 3,
                'min_lot_size': 200  # square meters
            },
            'commercial': {
                'max_height': 30,
                'max_density': 2.0,
                'setback_front': 10,
                'setback_sides': 5,
                'setback_rear': 8,
                'permitted_uses': ['office', 'retail', 'restaurant', 'hotel', 'mall', 'bank'],
                'max_floors': 10,
                'min_lot_size': 500
            },
            'industrial': {
                'max_height': 20,
                'max_density': 1.5,
                'setback_front': 15,
                'setback_sides': 10,
                'setback_rear': 12,
                'permitted_uses': ['manufacturing', 'warehouse', 'distribution', 'factory', 'plant'],
                'max_floors': 5,
                'min_lot_size': 1000
            }
        }

        # Environmental sensitivity zones
        self.environmental_zones = {
            'protected_areas': ['national_park', 'wildlife_sanctuary', 'wetland'],
            'water_bodies': ['river', 'lake', 'coastline'],
            'sensitive_ecosystems': ['mangrove', 'coral_reef', 'rainforest']
        }

    def analyze_construction_compliance(self, placemarks: List[Dict], project_location: Dict = None, satellite_detections: List[Dict] = None) -> Dict:
        """
        Comprehensive legal compliance analysis for construction placemarks with satellite image integration

        Args:
            placemarks: List of construction placemarks from KML
            project_location: Project location coordinates (lat, lng)
            satellite_detections: List of AI-detected constructions from satellite images

        Returns:
            Dict containing detailed compliance analysis
        """
        compliance_results = []

        # If satellite detections are provided, integrate them with KML data
        if satellite_detections:
            placemarks = self._integrate_satellite_detections(placemarks, satellite_detections)

        total_constructions = len(placemarks)

        for i, placemark in enumerate(placemarks):
            construction_id = f"construction_{i+1}"
            analysis = self._analyze_single_construction(placemark, project_location)
            analysis['construction_id'] = construction_id
            compliance_results.append(analysis)
        
        # Aggregate results
        legal_count = sum(1 for r in compliance_results if r['overall_status'] == 'legal')
        illegal_count = sum(1 for r in compliance_results if r['overall_status'] == 'illegal')
        requires_inspection = sum(1 for r in compliance_results if r['overall_status'] == 'requires_inspection')

        compliance_rate = round((legal_count / total_constructions) * 100, 1) if total_constructions > 0 else 0

        # Determine risk level
        if compliance_rate >= 80:
            risk_level = "Low"
        elif compliance_rate >= 60:
            risk_level = "Medium"
        else:
            risk_level = "High"

        return {
            'total_constructions': total_constructions,
            'legal_constructions': legal_count,
            'illegal_constructions': illegal_count,
            'requires_inspection': requires_inspection,
            'compliance_rate': compliance_rate,
            'risk_level': risk_level,
            'confidence_score': self._calculate_confidence_score(compliance_results),
            'detailed_analysis': compliance_results,
            'recommendations': self._generate_recommendations(compliance_results),
            'satellite_integration': bool(satellite_detections),
            'timestamp': datetime.utcnow().isoformat()
        }

    def _integrate_satellite_detections(self, placemarks: List[Dict], satellite_detections: List[Dict]) -> List[Dict]:
        """Integrate satellite AI detections with KML placemarks"""
        integrated_placemarks = placemarks.copy()

        for detection in satellite_detections:
            # Create a placemark from satellite detection
            satellite_placemark = {
                'name': detection.get('name', f"Satellite Detection {len(integrated_placemarks) + 1}"),
                'description': detection.get('description', 'Detected from satellite imagery'),
                'coordinates': detection.get('coordinates', ''),
                'geometry_type': detection.get('geometry_type', 'Polygon'),
                'satellite_detected': True,
                'detection_confidence': detection.get('confidence', 0),
                'construction_type': detection.get('class', 'unknown'),
                'area': detection.get('area', 0),
                'dimensions': detection.get('dimensions', {})
            }
            integrated_placemarks.append(satellite_placemark)

        return integrated_placemarks

    def _analyze_single_construction(self, placemark: Dict, project_location: Dict = None) -> Dict:
    
        name = placemark.get('name', 'Unknown')
        description = placemark.get('description', '').lower()
        coordinates = placemark.get('coordinates', '')
        geometry_type = placemark.get('geometry_type', 'Unknown')
        is_satellite_detected = placemark.get('satellite_detected', False)

        # Extract satellite detection metadata if available
        detection_confidence = placemark.get('detection_confidence', 0)
        construction_type = placemark.get('construction_type', 'unknown')
        area = placemark.get('area', 0)
        dimensions = placemark.get('dimensions', {})
        # Initialize analysis components
        zoning_analysis = self._check_zoning_compliance(placemark, project_location)
        boundary_analysis = self._check_boundary_compliance(placemark, project_location)
        permit_analysis = self._check_permit_requirements(placemark)
        environmental_analysis = self._check_environmental_impact(placemark, project_location)

        # Determine overall status based on all analyses
        # Give higher weight to critical factors like permits and zoning
        status_scores = {
            'zoning': 2 if zoning_analysis['status'] == 'compliant' else 0,  # Higher weight
            'boundary': 1 if boundary_analysis['status'] == 'compliant' else 0,
            'permit': 2 if permit_analysis['status'] == 'valid' else 0,  # Higher weight
            'environmental': 1 if environmental_analysis['status'] == 'acceptable' else 0
        }

        total_weight = 6  # 2+1+2+1
        overall_score = sum(status_scores.values()) / total_weight

        # More strict criteria for illegal detection
        if overall_score >= 0.8:  # 80% or higher = legal
            overall_status = 'legal'
        elif overall_score >= 0.5:  # 50-79% = requires inspection
            overall_status = 'requires_inspection'
        else:  # Below 50% = illegal
            overall_status = 'illegal'

        # Special case: if permit is invalid AND zoning is non-compliant, definitely illegal
        if (permit_analysis['status'] == 'invalid' and
            zoning_analysis['status'] == 'non_compliant'):
            overall_status = 'illegal'
            overall_score = 0.1  # Very low score

        # Generate detailed explanation of why construction is legal/illegal
        status_explanation = self._generate_status_explanation(
            overall_status, overall_score, zoning_analysis, boundary_analysis,
            permit_analysis, environmental_analysis
        )

        return {
            'name': name,
            'description': description,
            'geometry_type': geometry_type,
            'satellite_detected': is_satellite_detected,
            'detection_confidence': detection_confidence,
            'construction_type': construction_type,
            'area': area,
            'dimensions': dimensions,
            'overall_status': overall_status,
            'compliance_score': round(overall_score * 100, 1),
            'status_explanation': status_explanation,
            'zoning_analysis': zoning_analysis,
            'boundary_analysis': boundary_analysis,
            'permit_analysis': permit_analysis,
            'environmental_analysis': environmental_analysis,
            'recommendations': self._generate_construction_recommendations(
                zoning_analysis, boundary_analysis, permit_analysis, environmental_analysis
            )
        }

    def _check_zoning_compliance(self, placemark: Dict, project_location: Dict = None) -> Dict:
        """Check zoning regulation compliance"""
        description = placemark.get('description', '').lower()
        coordinates = placemark.get('coordinates', '')

        # Determine zoning type from description or location
        zoning_type = self._determine_zoning_type(description, project_location)

        if not zoning_type:
            return {
                'status': 'unknown',
                'reason': 'Unable to determine zoning type from available data',
                'zoning_type': None,
                'violations': []
            }

        rules = self.zoning_rules.get(zoning_type, {})
        violations = []

        # Check height (if available in description)
        height_match = self._extract_height_from_description(description)
        if height_match and rules.get('max_height'):
            if height_match > rules['max_height']:
                violations.append(f"Height {height_match}m exceeds maximum {rules['max_height']}m for {zoning_type} zone")

        # Check floors (if available in description)
        floors_match = self._extract_floors_from_description(description)
        if floors_match and rules.get('max_floors'):
            if floors_match > rules['max_floors']:
                violations.append(f"Number of floors {floors_match} exceeds maximum {rules['max_floors']} for {zoning_type} zone")

        # Check use type
        use_type = self._determine_use_type(description)
        if use_type and rules.get('permitted_uses'):
            if use_type not in rules['permitted_uses']:
                violations.append(f"Use type '{use_type}' not permitted in {zoning_type} zone")

        # Check lot size (if available in description)
        lot_size = self._extract_lot_size_from_description(description)
        if lot_size and rules.get('min_lot_size'):
            if lot_size < rules['min_lot_size']:
                violations.append(f"Lot size {lot_size} sqm is below minimum {rules['min_lot_size']} sqm for {zoning_type} zone")

        # Check geometry for density estimation
        geometry_analysis = self._analyze_geometry(coordinates)
        if geometry_analysis.get('estimated_area') and rules.get('max_density'):
            # Simple density check based on area
            estimated_density = geometry_analysis['estimated_area'] / 1000  # rough density calculation
            if estimated_density > rules['max_density']:
                violations.append(f"Estimated density {estimated_density:.2f} exceeds maximum {rules['max_density']} for {zoning_type} zone")

        status = 'compliant' if not violations else 'non_compliant'

        return {
            'status': status,
            'zoning_type': zoning_type,
            'rules_applied': rules,
            'violations': violations,
            'geometry_analysis': geometry_analysis
        }

    def _extract_floors_from_description(self, description: str) -> Optional[int]:
        """Extract number of floors from description"""
        import re
        match = re.search(r'(\d+)\s*(floors|stories|storeys)', description)
        if match:
            return int(match.group(1))
        return None

    def _extract_lot_size_from_description(self, description: str) -> Optional[float]:
        """Extract lot size in square meters from description"""
        import re
        match = re.search(r'(\d+(?:\.\d+)?)\s*(sqm|square meters|sq meters|m2)', description)
        if match:
            return float(match.group(1))
        return None

    def _check_boundary_compliance(self, placemark: Dict, project_location: Dict = None) -> Dict:
        """Check property boundary compliance"""
        coordinates = placemark.get('coordinates', '')
        geometry_type = placemark.get('geometry_type', 'Unknown')

        violations = []

        # Analyze geometry for boundary issues
        geometry_analysis = self._analyze_geometry(coordinates)

        if geometry_analysis.get('irregular_shape'):
            violations.append("Irregular construction shape may indicate boundary encroachment")

        if geometry_analysis.get('estimated_area'):
            # Check for unusually large constructions
            if geometry_analysis['estimated_area'] > 5000:  # 5000 sqm threshold
                violations.append("Construction area exceeds typical property boundaries")

        # Check for proximity to known boundaries (simplified)
        if project_location:
            boundary_check = self._check_proximity_to_boundaries(coordinates, project_location)
            violations.extend(boundary_check.get('violations', []))

        status = 'compliant' if not violations else 'non_compliant'

        return {
            'status': status,
            'violations': violations,
            'geometry_analysis': geometry_analysis,
            'boundary_check': boundary_check if project_location else None
        }

    def _check_permit_requirements(self, placemark: Dict) -> Dict:
        """Check permit requirements and validity"""
        description = placemark.get('description', '').lower()

        # Look for permit-related keywords
        permit_keywords = ['permit', 'license', 'approved', 'authorized', 'clearance']
        negative_permit_phrases = ['no permit', 'no license', 'without permit', 'without license', 'not permitted', 'not licensed']

        # Check for negative phrases indicating no permit
        has_negative_permit = any(phrase in description for phrase in negative_permit_phrases)
        has_permit_indicators = any(keyword in description for keyword in permit_keywords)

        violations = []

        if has_negative_permit:
            violations.append("Negative permit indicators found in construction description")
            status = 'invalid'
        elif not has_permit_indicators:
            violations.append("No permit indicators found in construction description")
            status = 'invalid'
        else:
            status = 'valid'

        # Check for construction type that requires special permits
        construction_type = self._determine_construction_type(description)
        special_permits_required = []

        if construction_type in ['high_rise', 'commercial_complex']:
            special_permits_required.append("Special permit required for high-rise/commercial construction")

        if construction_type == 'infrastructure':
            special_permits_required.append("Infrastructure development permit required")

        if special_permits_required:
            violations.extend(special_permits_required)
            status = 'invalid'

        return {
            'status': status,
            'violations': violations,
            'permit_indicators_found': has_permit_indicators,
            'special_permits_required': special_permits_required,
            'construction_type': construction_type
        }

    def _check_environmental_impact(self, placemark: Dict, project_location: Dict = None) -> Dict:
        """Check environmental impact and compliance"""
        description = placemark.get('description', '').lower()
        coordinates = placemark.get('coordinates', '')

        violations = []
        environmental_concerns = []

        # Check for proximity to protected areas
        if project_location:
            proximity_check = self._check_environmental_proximity(coordinates, project_location)
            violations.extend(proximity_check.get('violations', []))
            environmental_concerns.extend(proximity_check.get('concerns', []))

        # Check construction type for environmental impact
        construction_type = self._determine_construction_type(description)

        if construction_type == 'infrastructure':
            environmental_concerns.append("Infrastructure projects require environmental impact assessment")
            violations.append("Infrastructure projects require environmental impact assessment")

        if construction_type in ['industrial', 'mining']:
            environmental_concerns.append("Industrial/mining activities require environmental clearance")
            violations.append("Industrial/mining activities require environmental clearance")

        # Check for green space impact
        geometry_analysis = self._analyze_geometry(coordinates)
        if geometry_analysis.get('estimated_area', 0) > 2000:  # Large construction
            environmental_concerns.append("Large construction may impact green spaces and biodiversity")
            violations.append("Large construction may impact green spaces and biodiversity")

        status = 'acceptable' if not violations else 'unacceptable'

        return {
            'status': status,
            'violations': violations,
            'environmental_concerns': environmental_concerns,
            'requires_eia': len(environmental_concerns) > 0
        }

    def _determine_zoning_type(self, description: str, location: Dict = None) -> Optional[str]:
        """Determine zoning type from description or location"""
        desc_lower = description.lower()

        zoning_indicators = {
            'residential': ['residential', 'housing', 'apartment', 'home', 'villa'],
            'commercial': ['commercial', 'business', 'office', 'retail', 'shop'],
            'industrial': ['industrial', 'factory', 'manufacturing', 'warehouse']
        }

        for zone_type, indicators in zoning_indicators.items():
            if any(indicator in desc_lower for indicator in indicators):
                return zone_type

        # Default to residential if no clear indicators
        return 'residential'

    def _determine_use_type(self, description: str) -> Optional[str]:
        """Determine specific use type from description"""
        desc_lower = description.lower()

        use_types = {
            'single_family': ['single family', 'detached house', 'bungalow'],
            'duplex': ['duplex', 'semi-detached'],
            'townhouse': ['townhouse', 'row house'],
            'office': ['office', 'corporate'],
            'retail': ['retail', 'shop', 'store'],
            'restaurant': ['restaurant', 'cafe', 'food'],
            'hotel': ['hotel', 'resort', 'lodging'],
            'manufacturing': ['factory', 'production', 'manufacturing'],
            'warehouse': ['warehouse', 'storage', 'distribution']
        }

        for use_type, indicators in use_types.items():
            if any(indicator in desc_lower for indicator in indicators):
                return use_type

        return None

    def _determine_construction_type(self, description: str) -> str:
        """Determine construction type from description"""
        desc_lower = description.lower()

        if any(word in desc_lower for word in ['high rise', 'tower', 'skyscraper']):
            return 'high_rise'
        elif any(word in desc_lower for word in ['commercial', 'office', 'mall']):
            return 'commercial_complex'
        elif any(word in desc_lower for word in ['road', 'bridge', 'highway', 'railway']):
            return 'infrastructure'
        elif any(word in desc_lower for word in ['factory', 'industrial', 'manufacturing']):
            return 'industrial'
        else:
            return 'residential'

    def _extract_height_from_description(self, description: str) -> Optional[float]:
        """Extract building height from description"""
        import re

        # Look for height patterns like "15m", "15 meters", "15 stories"
        height_patterns = [
            r'(\d+(?:\.\d+)?)\s*m(?:eters?)?',
            r'(\d+(?:\.\d+)?)\s*stor(?:ies?|ys?)',
            r'height[:\s]+(\d+(?:\.\d+)?)'
        ]

        for pattern in height_patterns:
            match = re.search(pattern, description, re.IGNORECASE)
            if match:
                height = float(match.group(1))
                # Convert stories to approximate meters (3m per story)
                if 'stor' in pattern:
                    height *= 3
                return height

        return None

    def _analyze_geometry(self, coordinates: str) -> Dict:
        """Analyze geometric properties of construction"""
        if not coordinates:
            return {'error': 'No coordinates available'}

        try:
            # Parse coordinates
            coord_list = []
            for coord in coordinates.split():
                parts = coord.split(',')
                if len(parts) >= 2:
                    try:
                        lng, lat = float(parts[0]), float(parts[1])
                        coord_list.append((lng, lat))
                    except ValueError:
                        continue

            if not coord_list:
                return {'error': 'Unable to parse coordinates'}

            # Calculate basic geometric properties
            num_points = len(coord_list)

            # Estimate area using improved polygon area calculation with geodesic correction
            if num_points >= 3:
                area = self._calculate_geodesic_polygon_area(coord_list)
            else:
                area = 0

            # Check for irregular shapes with improved irregularity metric
            irregularity_score = self._calculate_improved_irregularity(coord_list)

            return {
                'num_points': num_points,
                'estimated_area': area,
                'irregular_shape': irregularity_score > 0.6,  # lowered threshold for sensitivity
                'irregularity_score': irregularity_score,
                'coordinates_parsed': len(coord_list)
            }

        except Exception as e:
            return {'error': f'Geometry analysis failed: {str(e)}'}

    def _calculate_geodesic_polygon_area(self, coordinates: List[Tuple[float, float]]) -> float:
        """Calculate polygon area using geodesic method (approximate)"""
        import pyproj
        from shapely.geometry import Polygon
        from shapely.ops import transform
        import functools

        if len(coordinates) < 3:
            return 0

        # Close the polygon if not already closed
        if coordinates[0] != coordinates[-1]:
            coordinates.append(coordinates[0])

        # Define projection to UTM for accurate area calculation
        proj_wgs84 = pyproj.Proj('epsg:4326')
        # Determine UTM zone from centroid longitude
        lon = sum([c[0] for c in coordinates[:-1]]) / (len(coordinates) - 1)
        utm_zone = int((lon + 180) / 6) + 1
        proj_utm = pyproj.Proj(proj='utm', zone=utm_zone, ellps='WGS84')

        project = functools.partial(
            pyproj.transform,
            proj_wgs84,
            proj_utm
        )

        polygon = Polygon(coordinates)
        projected_polygon = transform(project, polygon)
        area = projected_polygon.area  # in square meters

        return area

    def _calculate_improved_irregularity(self, coordinates: List[Tuple[float, float]]) -> float:
        """Calculate improved shape irregularity score based on edge length variance and angles"""
        import numpy as np

        if len(coordinates) < 3:
            return 0

        edge_lengths = []
        angles = []

        for i in range(len(coordinates)):
            x1, y1 = coordinates[i]
            x2, y2 = coordinates[(i + 1) % len(coordinates)]
            x3, y3 = coordinates[(i + 2) % len(coordinates)]

            # Edge length
            length = ((x2 - x1)**2 + (y2 - y1)**2)**0.5
            edge_lengths.append(length)

            # Angle at vertex x2,y2
            v1 = np.array([x1 - x2, y1 - y2])
            v2 = np.array([x3 - x2, y3 - y2])
            cos_angle = np.dot(v1, v2) / (np.linalg.norm(v1) * np.linalg.norm(v2))
            angle = np.arccos(np.clip(cos_angle, -1.0, 1.0))
            angles.append(angle)

        # Coefficient of variation for edge lengths
        mean_length = np.mean(edge_lengths)
        std_length = np.std(edge_lengths)
        cv_length = std_length / mean_length if mean_length != 0 else 1

        # Coefficient of variation for angles
        mean_angle = np.mean(angles)
        std_angle = np.std(angles)
        cv_angle = std_angle / mean_angle if mean_angle != 0 else 1

        # Combine metrics (weighted sum)
        irregularity_score = 0.6 * cv_length + 0.4 * cv_angle
        return min(irregularity_score, 1.0)  # Cap at 1.0

    def _calculate_polygon_area(self, coordinates: List[Tuple[float, float]]) -> float:
        """Calculate polygon area using shoelace formula"""
        if len(coordinates) < 3:
            return 0

        # Close the polygon if not already closed
        if coordinates[0] != coordinates[-1]:
            coordinates.append(coordinates[0])

        # Shoelace formula
        area = 0
        for i in range(len(coordinates) - 1):
            x1, y1 = coordinates[i]
            x2, y2 = coordinates[i + 1]
            area += x1 * y2 - x2 * y1

        return abs(area) / 2

    def _calculate_irregularity(self, coordinates: List[Tuple[float, float]]) -> float:
        """Calculate shape irregularity score"""
        if len(coordinates) < 3:
            return 0

        # Simple irregularity based on variance in edge lengths
        edge_lengths = []
        for i in range(len(coordinates)):
            x1, y1 = coordinates[i]
            x2, y2 = coordinates[(i + 1) % len(coordinates)]
            length = math.sqrt((x2 - x1)**2 + (y2 - y1)**2)
            edge_lengths.append(length)

        if not edge_lengths:
            return 0

        # Coefficient of variation as irregularity measure
        mean_length = sum(edge_lengths) / len(edge_lengths)
        if mean_length == 0:
            return 1

        variance = sum((length - mean_length)**2 for length in edge_lengths) / len(edge_lengths)
        std_dev = math.sqrt(variance)
        cv = std_dev / mean_length

        return min(cv, 1.0)  # Cap at 1.0

    def _check_proximity_to_boundaries(self, coordinates: str, project_location: Dict) -> Dict:
        """Check proximity to property boundaries (simplified)"""
        violations = []

        # This is a simplified check - in real implementation, would use GIS data
        # For now, just check if coordinates extend beyond reasonable property bounds

        try:
            coord_list = []
            for coord in coordinates.split():
                if ',' in coord:
                    parts = coord.split(',')
                    if len(parts) >= 2:
                        lng, lat = float(parts[0]), float(parts[1])
                        coord_list.append((lng, lat))

            if coord_list:
                # Calculate bounding box
                lats = [coord[1] for coord in coord_list]
                lngs = [coord[0] for coord in coord_list]

                lat_range = max(lats) - min(lats)
                lng_range = max(lngs) - min(lngs)

                # Convert to approximate meters (rough approximation)
                lat_meters = lat_range * 111000  # 1 degree lat ≈ 111km
                lng_meters = lng_range * 111000 * math.cos(math.radians(sum(lats)/len(lats)))  # Adjust for latitude

                # Flag unusually large constructions
                if lat_meters > 200 or lng_meters > 200:
                    violations.append("Construction footprint exceeds typical property boundaries")

        except Exception as e:
            violations.append(f"Boundary analysis failed: {str(e)}")

        return {
            'violations': violations,
            'bounding_box_analysis': {
                'lat_range_meters': lat_meters if 'lat_meters' in locals() else 0,
                'lng_range_meters': lng_meters if 'lng_meters' in locals() else 0
            }
        }

    def _check_environmental_proximity(self, coordinates: str, project_location: Dict) -> Dict:
        """Check proximity to environmental sensitive areas (simplified)"""
        violations = []
        concerns = []

        # This is a simplified check - in real implementation, would use environmental GIS data
        # For now, use basic heuristics

        try:
            coord_list = []
            for coord in coordinates.split():
                if ',' in coord:
                    parts = coord.split(',')
                    if len(parts) >= 2:
                        lng, lat = float(parts[0]), float(parts[1])
                        coord_list.append((lng, lat))

            if coord_list and project_location:
                project_lat = project_location.get('latitude', 0)
                project_lng = project_location.get('longitude', 0)

                # Check distance from project center to construction sites
                for i, (lng, lat) in enumerate(coord_list):
                    distance = self._calculate_distance(project_lat, project_lng, lat, lng)

                    # Flag constructions far from project center (potential boundary issues)
                    if distance > 1000:  # 1km threshold
                        concerns.append(f"Construction site {i+1} is {distance:.0f}m from project center")

        except Exception as e:
            concerns.append(f"Environmental proximity analysis failed: {str(e)}")

        return {
            'violations': violations,
            'concerns': concerns
        }

    def _calculate_distance(self, lat1: float, lng1: float, lat2: float, lng2: float) -> float:
        """Calculate distance between two points using Haversine formula"""
        R = 6371000  # Earth's radius in meters

        lat1_rad = math.radians(lat1)
        lat2_rad = math.radians(lat2)
        delta_lat = math.radians(lat2 - lat1)
        delta_lng = math.radians(lng2 - lng1)

        a = math.sin(delta_lat/2) * math.sin(delta_lat/2) + \
            math.cos(lat1_rad) * math.cos(lat2_rad) * \
            math.sin(delta_lng/2) * math.sin(delta_lng/2)

        c = 2 * math.atan2(math.sqrt(a), math.sqrt(1-a))

        return R * c

    def _calculate_confidence_score(self, compliance_results: List[Dict]) -> float:
        """Calculate overall confidence score for the analysis"""
        if not compliance_results:
            return 0

        # Base confidence on completeness of analysis
        confidence_factors = []

        for result in compliance_results:
            factors = 0
            if result.get('zoning_analysis', {}).get('status') != 'unknown':
                factors += 1
            if result.get('boundary_analysis'):
                factors += 1
            if result.get('permit_analysis'):
                factors += 1
            if result.get('environmental_analysis'):
                factors += 1

            confidence_factors.append(factors / 4)  # Normalize to 0-1

        avg_confidence = sum(confidence_factors) / len(confidence_factors)
        return round(avg_confidence * 100, 1)

    def _generate_recommendations(self, compliance_results: List[Dict]) -> List[str]:
        """Generate overall recommendations based on analysis"""
        recommendations = []

        illegal_count = sum(1 for r in compliance_results if r['overall_status'] == 'illegal')
        inspection_count = sum(1 for r in compliance_results if r['overall_status'] == 'requires_inspection')

        if illegal_count > 0:
            recommendations.append(f"{illegal_count} constructions appear to be non-compliant. Immediate action required.")

        if inspection_count > 0:
            recommendations.append(f"{inspection_count} constructions require field inspection for verification.")

        # Check for common issues
        zoning_violations = sum(1 for r in compliance_results
                              if r.get('zoning_analysis', {}).get('status') == 'non_compliant')

        if zoning_violations > 0:
            recommendations.append("Zoning violations detected. Review local zoning regulations.")

        environmental_concerns = sum(1 for r in compliance_results
                                   if r.get('environmental_analysis', {}).get('requires_eia'))

        if environmental_concerns > 0:
            recommendations.append("Environmental impact assessment may be required for certain constructions.")

        return recommendations

    def _generate_status_explanation(self, overall_status: str, overall_score: float,
                                   zoning: Dict, boundary: Dict, permit: Dict, environmental: Dict) -> Dict:
        """Generate detailed explanation of why construction has its status"""
        explanation = {
            'overall_reason': '',
            'criteria_analysis': {},
            'violations_found': [],
            'compliances_found': []
        }

        # Analyze each criterion
        criteria_analysis = {}

        # Zoning analysis
        zoning_status = zoning.get('status', 'unknown')
        criteria_analysis['zoning'] = {
            'status': zoning_status,
            'weight': 2,
            'score_contribution': 2 if zoning_status == 'compliant' else 0,
            'details': []
        }

        if zoning_status == 'compliant':
            explanation['compliances_found'].append("Zoning regulations are compliant")
            criteria_analysis['zoning']['details'].append("Construction meets all zoning requirements")
        elif zoning_status == 'non_compliant':
            violations = zoning.get('violations', [])
            explanation['violations_found'].extend(violations)
            criteria_analysis['zoning']['details'].extend(violations)
        else:
            criteria_analysis['zoning']['details'].append("Unable to determine zoning compliance")

        # Boundary analysis
        boundary_status = boundary.get('status', 'unknown')
        criteria_analysis['boundary'] = {
            'status': boundary_status,
            'weight': 1,
            'score_contribution': 1 if boundary_status == 'compliant' else 0,
            'details': []
        }

        if boundary_status == 'compliant':
            explanation['compliances_found'].append("Boundary compliance verified")
            criteria_analysis['boundary']['details'].append("Construction respects property boundaries")
        elif boundary_status == 'non_compliant':
            violations = boundary.get('violations', [])
            explanation['violations_found'].extend(violations)
            criteria_analysis['boundary']['details'].extend(violations)
        else:
            criteria_analysis['boundary']['details'].append("Boundary analysis incomplete")

        # Permit analysis
        permit_status = permit.get('status', 'unknown')
        criteria_analysis['permit'] = {
            'status': permit_status,
            'weight': 2,
            'score_contribution': 2 if permit_status == 'valid' else 0,
            'details': []
        }

        if permit_status == 'valid':
            explanation['compliances_found'].append("Permit requirements satisfied")
            criteria_analysis['permit']['details'].append("All necessary permits appear to be in place")
        elif permit_status == 'invalid':
            violations = permit.get('violations', [])
            explanation['violations_found'].extend(violations)
            criteria_analysis['permit']['details'].extend(violations)
        else:
            criteria_analysis['permit']['details'].append("Permit status unclear")

        # Environmental analysis
        env_status = environmental.get('status', 'unknown')
        criteria_analysis['environmental'] = {
            'status': env_status,
            'weight': 1,
            'score_contribution': 1 if env_status == 'acceptable' else 0,
            'details': []
        }

        if env_status == 'acceptable':
            explanation['compliances_found'].append("Environmental impact acceptable")
            criteria_analysis['environmental']['details'].append("Construction meets environmental standards")
        elif env_status == 'unacceptable':
            violations = environmental.get('violations', [])
            explanation['violations_found'].extend(violations)
            criteria_analysis['environmental']['details'].extend(violations)
        else:
            criteria_analysis['environmental']['details'].append("Environmental assessment incomplete")

        explanation['criteria_analysis'] = criteria_analysis

        # Generate overall reason based on status
        total_score = sum(c['score_contribution'] for c in criteria_analysis.values())
        max_score = sum(c['weight'] for c in criteria_analysis.values())

        if overall_status == 'legal':
            explanation['overall_reason'] = f"Construction classified as LEGAL with compliance score of {overall_score*100:.1f}%. " \
                                          f"All critical criteria (zoning and permits) are compliant, achieving a weighted score of {total_score}/{max_score}."
        elif overall_status == 'requires_inspection':
            explanation['overall_reason'] = f"Construction REQUIRES INSPECTION with compliance score of {overall_score*100:.1f}%. " \
                                          f"Some criteria show partial compliance (weighted score: {total_score}/{max_score}), requiring field verification."
        else:  # illegal
            critical_violations = []
            if zoning_status == 'non_compliant':
                critical_violations.append("zoning violations")
            if permit_status == 'invalid':
                critical_violations.append("invalid permits")

            violation_text = " and ".join(critical_violations) if critical_violations else "multiple compliance issues"

            explanation['overall_reason'] = f"Construction classified as ILLEGAL due to {violation_text}. " \
                                              f"Compliance score of {overall_score*100:.1f}% indicates significant violations " \
                                              f"(weighted score: {total_score}/{max_score})."

        return explanation

    def _generate_construction_recommendations(self, zoning: Dict, boundary: Dict,
                                             permit: Dict, environmental: Dict) -> List[str]:
        """Generate specific recommendations for a single construction"""
        recommendations = []

        if zoning.get('status') == 'non_compliant':
            recommendations.append("Address zoning violations before proceeding")

        if boundary.get('status') == 'non_compliant':
            recommendations.append("Verify property boundaries and obtain survey")

        if permit.get('status') == 'invalid':
            recommendations.append("Obtain necessary permits and approvals")

        if environmental.get('status') == 'unacceptable':
            recommendations.append("Conduct environmental impact assessment")

        if not recommendations:
            recommendations.append("Construction appears compliant - proceed with monitoring")

        return recommendations


# Global instance for use in the application
legal_engine = LegalComplianceEngine()
