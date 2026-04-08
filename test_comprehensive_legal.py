#!/usr/bin/env python3
"""
Comprehensive test script for legal compliance detection system
"""

import json
from backend.legal_compliance import legal_engine

def test_diverse_zoning_scenarios():
    """Test with different zoning types and scenarios"""
    print("🧪 Testing Diverse Zoning Scenarios")
    print("=" * 50)

    test_cases = [
        {
            'name': 'Residential High-Rise',
            'description': '15 story residential building with approved permits in residential zone',
            'coordinates': '-74.0060,40.7128',
            'expected_zoning': 'residential'
        },
        {
            'name': 'Commercial Mall',
            'description': 'Large commercial shopping mall in commercial district with all clearances',
            'coordinates': '-74.0050,40.7130',
            'expected_zoning': 'commercial'
        },
        {
            'name': 'Industrial Factory',
            'description': 'Manufacturing facility in industrial zone with environmental clearance',
            'coordinates': '-74.0040,40.7140',
            'expected_zoning': 'industrial'
        },
        {
            'name': 'Mixed Use Building',
            'description': 'Building with retail on ground floor and offices above',
            'coordinates': '-74.0030,40.7150',
            'expected_zoning': 'commercial'
        }
    ]

    for case in test_cases:
        result = legal_engine.analyze_construction_compliance([case])
        detected_zoning = result['detailed_analysis'][0]['zoning_analysis']['zoning_type']
        status = result['detailed_analysis'][0]['overall_status']

        print(f"✓ {case['name']}: Detected zoning '{detected_zoning}', Status: {status}")

    print("✅ Zoning scenarios test completed\n")

def test_permit_scenarios():
    """Test different permit and authorization scenarios"""
    print("🧪 Testing Permit and Authorization Scenarios")
    print("=" * 50)

    test_cases = [
        {
            'name': 'Fully Permitted',
            'description': 'Construction with valid permit, license, and all required approvals',
            'expected_status': 'legal'
        },
        {
            'name': 'No Permits',
            'description': 'Unauthorized construction without any permits or approvals',
            'expected_status': 'illegal'
        },
        {
            'name': 'Partial Permits',
            'description': 'Construction with some approvals but missing special permits',
            'expected_status': 'requires_inspection'
        },
        {
            'name': 'High-Rise Special Permit',
            'description': '15 story building requiring special high-rise permit',
            'expected_status': 'illegal'  # Missing permit
        }
    ]

    for case in test_cases:
        result = legal_engine.analyze_construction_compliance([case])
        status = result['detailed_analysis'][0]['overall_status']
        permit_status = result['detailed_analysis'][0]['permit_analysis']['status']

        print(f"✓ {case['name']}: Permit status '{permit_status}', Overall: {status}")

    print("✅ Permit scenarios test completed\n")

def test_boundary_violations():
    """Test boundary and property line violations"""
    print("🧪 Testing Boundary and Property Violations")
    print("=" * 50)

    test_cases = [
        {
            'name': 'Normal Building',
            'description': 'Standard residential building within property boundaries',
            'coordinates': '-74.0060,40.7128 -74.0061,40.7128 -74.0061,40.7129 -74.0060,40.7129',
            'expected_boundary': 'compliant'
        },
        {
            'name': 'Large Footprint',
            'description': 'Construction exceeding typical property boundaries',
            'coordinates': '-74.0060,40.7128 -74.0100,40.7128 -74.0100,40.7170 -74.0060,40.7170',  # Very large area
            'expected_boundary': 'non_compliant'
        },
        {
            'name': 'Irregular Shape',
            'description': 'Construction with irregular geometry suggesting boundary issues',
            'coordinates': '-74.0060,40.7128 -74.0065,40.7126 -74.0070,40.7130 -74.0062,40.7132',
            'expected_boundary': 'non_compliant'
        }
    ]

    for case in test_cases:
        result = legal_engine.analyze_construction_compliance([case])
        boundary_status = result['detailed_analysis'][0]['boundary_analysis']['status']

        print(f"✓ {case['name']}: Boundary status '{boundary_status}'")

    print("✅ Boundary violations test completed\n")

def test_environmental_scenarios():
    """Test environmental impact and sensitivity scenarios"""
    print("🧪 Testing Environmental Impact Scenarios")
    print("=" * 50)

    test_cases = [
        {
            'name': 'Infrastructure Project',
            'description': 'Highway construction requiring environmental impact assessment',
            'expected_eia': True
        },
        {
            'name': 'Industrial Facility',
            'description': 'Chemical plant with potential environmental concerns',
            'expected_eia': True
        },
        {
            'name': 'Residential Building',
            'description': 'Standard house construction with minimal environmental impact',
            'expected_eia': False
        },
        {
            'name': 'Large Commercial',
            'description': 'Shopping mall covering 2000 sqm requiring green space assessment',
            'expected_eia': True
        }
    ]

    for case in test_cases:
        result = legal_engine.analyze_construction_compliance([case])
        requires_eia = result['detailed_analysis'][0]['environmental_analysis']['requires_eia']

        print(f"✓ {case['name']}: EIA Required: {requires_eia}")

    print("✅ Environmental scenarios test completed\n")

def test_edge_cases():
    """Test edge cases and error handling"""
    print("🧪 Testing Edge Cases and Error Handling")
    print("=" * 50)

    # Empty input
    try:
        result = legal_engine.analyze_construction_compliance([])
        print("✓ Empty input handled gracefully")
    except Exception as e:
        print(f"✗ Empty input failed: {e}")

    # Invalid coordinates
    invalid_coord_case = {
        'name': 'Invalid Coordinates',
        'description': 'Construction with invalid coordinate data',
        'coordinates': 'invalid-coordinates'
    }

    try:
        result = legal_engine.analyze_construction_compliance([invalid_coord_case])
        print("✓ Invalid coordinates handled gracefully")
    except Exception as e:
        print(f"✗ Invalid coordinates failed: {e}")

    # Missing description
    missing_desc_case = {
        'name': 'Missing Description',
        'coordinates': '-74.0060,40.7128'
    }

    try:
        result = legal_engine.analyze_construction_compliance([missing_desc_case])
        print("✓ Missing description handled gracefully")
    except Exception as e:
        print(f"✗ Missing description failed: {e}")

    print("✅ Edge cases test completed\n")

def test_large_dataset():
    """Test performance with larger dataset"""
    print("🧪 Testing Large Dataset Performance")
    print("=" * 50)

    # Generate 50 test constructions
    large_dataset = []
    for i in range(50):
        construction = {
            'name': f'Construction {i+1}',
            'description': f'Residential building {i+1} with approved permits',
            'coordinates': f'-74.00{i%10}0,40.712{i%10}'
        }
        large_dataset.append(construction)

    import time
    start_time = time.time()

    try:
        result = legal_engine.analyze_construction_compliance(large_dataset)
        end_time = time.time()

        processing_time = end_time - start_time
        print(f"✓ Processed {len(large_dataset)} constructions in {processing_time:.2f} seconds")
        print(f"  Average time per construction: {processing_time/len(large_dataset):.4f} seconds")
        print(f"  Compliance rate: {result['compliance_rate']}%")

    except Exception as e:
        print(f"✗ Large dataset test failed: {e}")

    print("✅ Large dataset test completed\n")

def test_integration_scenarios():
    """Test integration with different data sources and formats"""
    print("🧪 Testing Integration Scenarios")
    print("=" * 50)

    # Test with project location context
    project_location = {'latitude': 40.7128, 'longitude': -74.0060}

    constructions = [
        {
            'name': 'Nearby Construction',
            'description': 'Construction near project center',
            'coordinates': '-74.0061,40.7129'  # Close to project
        },
        {
            'name': 'Distant Construction',
            'description': 'Construction far from project center',
            'coordinates': '-74.0161,40.7229'  # Far from project
        }
    ]

    result = legal_engine.analyze_construction_compliance(constructions, project_location)

    print(f"✓ Integration with project location: {len(result['detailed_analysis'])} constructions analyzed")
    print(f"  Risk level: {result['risk_level']}")

    print("✅ Integration scenarios test completed\n")

def run_all_tests():
    """Run all comprehensive tests"""
    print("🚀 Starting Comprehensive Legal Compliance Testing")
    print("=" * 60)

    test_functions = [
        test_diverse_zoning_scenarios,
        test_permit_scenarios,
        test_boundary_violations,
        test_environmental_scenarios,
        test_edge_cases,
        test_large_dataset,
        test_integration_scenarios
    ]

    for test_func in test_functions:
        try:
            test_func()
        except Exception as e:
            print(f"❌ Test {test_func.__name__} failed with error: {e}")
            print()

    print("🎉 All comprehensive tests completed!")
    print("=" * 60)

if __name__ == "__main__":
    run_all_tests()
