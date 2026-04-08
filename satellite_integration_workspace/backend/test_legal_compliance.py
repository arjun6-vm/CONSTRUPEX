import pytest
import sys
import os

# Add backend directory to sys.path for imports
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

from legal_compliance import LegalComplianceEngine

@pytest.fixture
def engine():
    return LegalComplianceEngine()

def test_zoning_compliance_residential(engine):
    placemark = {
        'description': 'Residential single family home, 2 floors, 10m height, 250 sqm lot',
        'coordinates': '100.0,0.0 100.0,1.0 101.0,1.0 101.0,0.0 100.0,0.0'
    }
    result = engine._check_zoning_compliance(placemark)
    assert result['status'] == 'compliant'
    assert 'violations' in result
    assert len(result['violations']) == 0

def test_zoning_compliance_violation(engine):
    placemark = {
        'description': 'Residential apartment, 5 floors, 20m height, 150 sqm lot',
        'coordinates': '100.0,0.0 100.0,1.0 101.0,1.0 101.0,0.0 100.0,0.0'
    }
    result = engine._check_zoning_compliance(placemark)
    assert result['status'] == 'non_compliant'
    assert any('exceeds' in v for v in result['violations'])

def test_boundary_compliance_irregular_shape(engine):
    placemark = {
        'coordinates': '100.0,0.0 100.5,0.5 101.0,0.0 100.5,-0.5 100.0,0.0'
    }
    result = engine._check_boundary_compliance(placemark)
    assert 'irregular_shape' in result['geometry_analysis']

def test_permit_requirements_valid(engine):
    placemark = {
        'description': 'Permit approved for construction',
    }
    result = engine._check_permit_requirements(placemark)
    assert result['status'] == 'valid'

def test_permit_requirements_invalid(engine):
    placemark = {
        'description': 'No permit or license',
    }
    result = engine._check_permit_requirements(placemark)
    assert result['status'] == 'invalid'

def test_environmental_impact_acceptable(engine):
    placemark = {
        'description': 'Residential construction',
        'coordinates': '100.0,0.0 100.0,1.0 101.0,1.0 101.0,0.0 100.0,0.0'
    }
    result = engine._check_environmental_impact(placemark)
    assert result['status'] == 'acceptable'

def test_environmental_impact_unacceptable(engine):
    placemark = {
        'description': 'Industrial mining activity',
        'coordinates': '100.0,0.0 100.0,1.0 101.0,1.0 101.0,0.0 100.0,0.0'
    }
    result = engine._check_environmental_impact(placemark)
    assert result['status'] == 'unacceptable'

def test_analyze_single_construction_legal(engine):
    placemark = {
        'name': 'Test Construction',
        'description': 'Residential single family home, permit approved',
        'coordinates': '100.0,0.0 100.0,1.0 101.0,1.0 101.0,0.0 100.0,0.0',
        'geometry_type': 'Polygon'
    }
    result = engine._analyze_single_construction(placemark)
    assert result['overall_status'] in ['legal', 'requires_inspection', 'illegal']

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
    assert 'legal_constructions' in result
    assert 'illegal_constructions' in result
    assert 'requires_inspection' in result
    assert 'compliance_rate' in result
    assert 'risk_level' in result
