#!/usr/bin/env python3
"""
Test script for legal and illegal construction detection
"""

import json
from backend.legal_compliance import legal_engine

def test_legal_illegal_detection():
    """Test legal and illegal construction detection"""
    print("🧪 Testing Legal and Illegal Construction Detection")
    print("=" * 60)

    # Test data with both legal and illegal constructions
    test_data = [
        {
            'name': 'Legal Residential Building',
            'description': 'Approved residential construction with valid permit and proper zoning',
            'coordinates': '-74.0060,40.7128',
            'geometry_type': 'Polygon'
        },
        {
            'name': 'Illegal Commercial Building',
            'description': 'Unauthorized commercial development in residential zone without permit',
            'coordinates': '-74.0065,40.7125',
            'geometry_type': 'Polygon'
        },
        {
            'name': 'Requires Inspection Building',
            'description': 'Construction with unclear compliance status',
            'coordinates': '-74.0055,40.7130',
            'geometry_type': 'Point'
        }
    ]

    print(f"Testing with {len(test_data)} constructions...")

    # Run analysis
    result = legal_engine.analyze_construction_compliance(test_data)

    # Display summary
    print("\n📊 Analysis Summary:")
    print(f"   Total Constructions: {result['total_constructions']}")
    print(f"   Legal Constructions: {result['legal_constructions']}")
    print(f"   Illegal Constructions: {result['illegal_constructions']}")
    print(f"   Requires Inspection: {result['requires_inspection']}")
    print(f"   Compliance Rate: {result['compliance_rate']}%")
    print(f"   Risk Level: {result['risk_level']}")
    print(f"   Confidence Score: {result['confidence_score']}%")

    # Display detailed analysis
    print("\n📋 Detailed Analysis:")
    for i, item in enumerate(result['detailed_analysis'], 1):
        print(f"\n{i}. {item['name']}")
        print(f"   Status: {item['overall_status'].upper()}")
        print(f"   Compliance Score: {item['compliance_score']}%")
        print(f"   Zoning: {item['zoning_analysis']['status']}")
        print(f"   Permits: {item['permit_analysis']['status']}")
        print(f"   Boundaries: {item['boundary_analysis']['status']}")
        print(f"   Environment: {item['environmental_analysis']['status']}")

        if item['recommendations']:
            print(f"   Recommendations: {item['recommendations'][0]}")

    # Display overall recommendations
    if result['recommendations']:
        print("\n💡 Overall Recommendations:")
        for rec in result['recommendations']:
            print(f"   • {rec}")

    print("\n✅ Legal/Illegal Detection Test Completed!")
    return result

if __name__ == "__main__":
    test_legal_illegal_detection()
