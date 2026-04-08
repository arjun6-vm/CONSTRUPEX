import pytest
from legal_compliance import LegalComplianceEngine

@pytest.fixture
def engine():
    return LegalComplianceEngine()

def test_integrate_satellite_detections_basic(engine):
    """Test basic satellite detection integration"""
    placemarks = [
        {
            'name': 'KML Construction 1',
            'description': 'Residential building',
            'coordinates': '100.0,0.0 100.0,1.0 101.0,1.0 101.0,0.0 100.0,0.0'
        }
    ]

    satellite_detections = [
        {
            'name': 'Satellite Detection 1',
            'description': 'Detected construction from satellite imagery',
            'coordinates': '102.0,0.0 102.0,1.0 103.0,1.0 103.0,0.0 102.0,0.0',
            'class': 'building',
            'confidence': 0.85,
            'area': 1000,
            'dimensions': {'width': 10, 'height': 10}
        }
    ]

    integrated = engine._integrate_satellite_detections(placemarks, satellite_detections)

    assert len(integrated) == 2
    assert integrated[0]['name'] == 'KML Construction 1'
    assert integrated[1]['name'] == 'Satellite Detection 1'
    assert integrated[1]['satellite_detected'] == True
    assert integrated[1]['detection_confidence'] == 0.85
    assert integrated[1]['construction_type'] == 'building'

def test_integrate_satellite_detections_empty(engine):
    """Test integration with empty satellite detections"""
    placemarks = [
        {
            'name': 'KML Construction 1',
            'description': 'Residential building'
        }
    ]

    integrated = engine._integrate_satellite_detections(placemarks, [])

    assert len(integrated) == 1
    assert integrated[0]['name'] == 'KML Construction 1'
    assert integrated[0].get('satellite_detected') != True

def test_analyze_construction_compliance_with_satellite(engine):
    """Test full compliance analysis with satellite detections"""
    placemarks = [
        {
            'name': 'KML Construction 1',
            'description': 'Residential building with permit',
            'coordinates': '100.0,0.0 100.0,1.0 101.0,1.0 101.0,0.0 100.0,0.0'
        }
    ]

    satellite_detections = [
        {
            'name': 'Satellite Building',
            'description': 'Large commercial building detected',
            'coordinates': '102.0,0.0 102.0,2.0 104.0,2.0 104.0,0.0 102.0,0.0',
            'class': 'commercial',
            'confidence': 0.92,
            'area': 4000,
            'dimensions': {'width': 20, 'height': 20}
        }
    ]

    result = engine.analyze_construction_compliance(placemarks, satellite_detections=satellite_detections)

    assert result['total_constructions'] == 2
    assert result['satellite_integration'] == True
    assert 'detailed_analysis' in result
    assert len(result['detailed_analysis']) == 2

    # Check that satellite detection is marked
    satellite_analysis = next(a for a in result['detailed_analysis'] if a['satellite_detected'])
    assert satellite_analysis['satellite_detected'] == True
    assert satellite_analysis['detection_confidence'] == 0.92

def test_satellite_detection_low_confidence(engine):
    """Test handling of low confidence satellite detections"""
    placemarks = []

    satellite_detections = [
        {
            'name': 'Low Confidence Detection',
            'description': 'Uncertain construction detection',
            'coordinates': '100.0,0.0 100.0,1.0 101.0,1.0 101.0,0.0 100.0,0.0',
            'class': 'unknown',
            'confidence': 0.45,
            'area': 500,
            'dimensions': {'width': 5, 'height': 5}
        }
    ]

    result = engine.analyze_construction_compliance(placemarks, satellite_detections=satellite_detections)

    assert result['total_constructions'] == 1
    assert result['satellite_integration'] == True

    analysis = result['detailed_analysis'][0]
    assert analysis['satellite_detected'] == True
    assert analysis['detection_confidence'] == 0.45
    assert analysis['construction_type'] == 'unknown'

def test_satellite_detection_large_area(engine):
    """Test handling of large area satellite detections"""
    placemarks = []

    satellite_detections = [
        {
            'name': 'Large Industrial Complex',
            'description': 'Large industrial facility',
            'coordinates': '100.0,0.0 100.0,5.0 105.0,5.0 105.0,0.0 100.0,0.0',
            'class': 'industrial',
            'confidence': 0.88,
            'area': 25000,  # Large area
            'dimensions': {'width': 50, 'height': 50}
        }
    ]

    result = engine.analyze_construction_compliance(placemarks, satellite_detections=satellite_detections)

    assert result['total_constructions'] == 1
    analysis = result['detailed_analysis'][0]

    # Large industrial constructions should trigger environmental concerns
    assert analysis['environmental_analysis']['status'] == 'unacceptable'
    assert any('Large construction may impact green spaces' in concern
               for concern in analysis['environmental_analysis']['environmental_concerns'])

def test_combined_kml_satellite_analysis(engine):
    """Test analysis combining KML and satellite data"""
    placemarks = [
        {
            'name': 'Approved Residential',
            'description': 'Residential building with permit approved',
            'coordinates': '100.0,0.0 100.0,1.0 101.0,1.0 101.0,0.0 100.0,0.0'
        }
    ]

    satellite_detections = [
        {
            'name': 'Unpermitted Commercial',
            'description': 'Commercial building without permits',
            'coordinates': '102.0,0.0 102.0,1.0 103.0,1.0 103.0,0.0 102.0,0.0',
            'class': 'commercial',
            'confidence': 0.90,
            'area': 1000,
            'dimensions': {'width': 10, 'height': 10}
        }
    ]

    result = engine.analyze_construction_compliance(placemarks, satellite_detections=satellite_detections)

    assert result['total_constructions'] == 2

    # Find analyses by type
    residential_analysis = next(a for a in result['detailed_analysis'] if 'Residential' in a['name'])
    commercial_analysis = next(a for a in result['detailed_analysis'] if 'Commercial' in a['name'])

    # Residential should be legal (has permit)
    assert residential_analysis['overall_status'] in ['legal', 'requires_inspection']

    # Commercial should be illegal (no permit mentioned)
    assert commercial_analysis['permit_analysis']['status'] == 'invalid'
    assert commercial_analysis['overall_status'] in ['illegal', 'requires_inspection']

def test_satellite_detection_edge_cases(engine):
    """Test edge cases for satellite detections"""
    # Empty detections
    result = engine.analyze_construction_compliance([], satellite_detections=[])
    assert result['total_constructions'] == 0
    assert result['satellite_integration'] == False

    # Only satellite detections
    satellite_detections = [
        {
            'name': 'Only Satellite',
            'description': 'Construction detected only from satellite',
            'coordinates': '100.0,0.0 100.0,1.0 101.0,1.0 101.0,0.0 100.0,0.0',
            'class': 'residential',
            'confidence': 0.75,
            'area': 800,
            'dimensions': {'width': 8, 'height': 8}
        }
    ]

    result = engine.analyze_construction_compliance([], satellite_detections=satellite_detections)
    assert result['total_constructions'] == 1
    assert result['satellite_integration'] == True
    assert result['detailed_analysis'][0]['satellite_detected'] == True
