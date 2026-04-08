import pytest
from legal_compliance import LegalComplianceEngine

@pytest.fixture
def engine():
    return LegalComplianceEngine()

def test_analyze_construction_compliance(engine):
    placemarks = [
        {
            'name': 'Construction 1',
            'description': 'Residential single family home, permit approved',
            'coordinates': '100.0,0.0 100.0,1.0 101.0,1.0 101.0,0.0 100.0,0.0',
            'geometry_type': 'Polygon'
        },
        {
            'name': 'Construction 2',
            'description': 'Industrial factory, no permit',
            'coordinates': '102.0,0.0 102.0,1.0 103.0,1.0 103.0,0.0 102.0,0.0',
            'geometry_type': 'Polygon'
        }
    ]
    result = engine.analyze_construction_compliance(placemarks)
    assert 'total_constructions' in result
    assert result['total_constructions'] == 2
    assert 'high_risk_count' in result
    assert 'risk_level' in result
    assert 'compliance_rate' in result
    assert 'average_risk_score' in result
    assert 'detailed_analysis' in result
    assert len(result['detailed_analysis']) == 2
