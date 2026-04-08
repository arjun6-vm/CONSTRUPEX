import pytest
from legal_compliance import LegalComplianceEngine

@pytest.fixture
def engine():
    return LegalComplianceEngine()

def test_analyze_construction_compliance_with_satellite(engine):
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
    assert 'detailed_analysis' in result
    assert len(result['detailed_analysis']) == 2
    
def test_satellite_detection_edge_cases(engine):
    result = engine.analyze_construction_compliance([], satellite_detections=[])
    assert result['total_constructions'] == 0
