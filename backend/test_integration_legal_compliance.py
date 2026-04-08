import pytest
from legal_compliance import LegalComplianceEngine

@pytest.fixture
def engine():
    return LegalComplianceEngine()

def test_integration_analyze_construction_compliance(engine):
    placemarks = [
        {
            'name': 'Construction 1',
            'description': 'Residential single family home with permit',
            'coordinates': '100.0,0.0 100.0,1.0 101.0,1.0 101.0,0.0 100.0,0.0',
            'geometry_type': 'Polygon'
        }
    ]
    result = engine.analyze_construction_compliance(placemarks)
    assert result['total_constructions'] == 1
    assert 'recommendations' in result
    assert 'detailed_analysis' in result
    
    analysis = result['detailed_analysis'][0]
    assert 'risk_score' in analysis
    assert 'risk_factors' in analysis
