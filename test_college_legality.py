#!/usr/bin/env python3
"""
Comprehensive test script to demonstrate legality detection accuracy across various construction types and locations
"""

import json
from backend.legal_compliance import legal_engine

def test_comprehensive_construction_legality():
    """Test legality detection across various construction types and locations"""
    print("🏗️  COMPREHENSIVE CONSTRUCTION LEGALITY DETECTION TEST")
    print("=" * 70)

    # Diverse construction scenarios across different locations and types
    test_scenarios = [
        # College/Educational Constructions
        {
            'name': 'College Academic Building',
            'description': '4-story academic building with classrooms and labs, approved under educational institution zoning, valid construction permit obtained, within campus boundaries, environmental clearance granted',
            'coordinates': '-74.0060,40.7128 -74.0062,40.7128 -74.0062,40.7130 -74.0060,40.7130',
            'expected_legality': 'LEGAL',
            'category': 'Educational'
        },
        {
            'name': 'Student Hostel Block',
            'description': '6-story student residence building, constructed in residential zone without special permit, exceeds height limit, potential boundary encroachment',
            'coordinates': '-74.0055,40.7125 -74.0058,40.7125 -74.0058,40.7128 -74.0055,40.7128',
            'expected_legality': 'ILLEGAL',
            'category': 'Educational'
        },
        {
            'name': 'Research Laboratory',
            'description': 'Advanced research facility with chemical labs, constructed in commercial zone without industrial permit, potential environmental concerns',
            'coordinates': '-74.0070,40.7115 -74.0075,40.7115 -74.0075,40.7120 -74.0070,40.7120',
            'expected_legality': 'REQUIRES_INSPECTION',
            'category': 'Educational'
        },

        # Residential Constructions
        {
            'name': 'Approved Residential Complex',
            'description': '3-story residential apartment building, approved residential zoning, valid building permit, within density limits, environmental assessment completed',
            'coordinates': '-87.6298,41.8781 -87.6300,41.8781 -87.6300,41.8783 -87.6298,41.8783',
            'expected_legality': 'LEGAL',
            'category': 'Residential'
        },
        {
            'name': 'Unauthorized Residential Addition',
            'description': 'Illegal second-floor addition to single-family home, no permit obtained, exceeds zoning height limits, potential code violations',
            'coordinates': '-118.2437,34.0522 -118.2440,34.0522 -118.2440,34.0525 -118.2437,34.0525',
            'expected_legality': 'ILLEGAL',
            'category': 'Residential'
        },

        # Commercial Constructions
        {
            'name': 'Shopping Mall Development',
            'description': 'Large commercial shopping center, approved commercial zoning, special use permit granted, traffic impact study completed, within commercial district',
            'coordinates': '-122.4194,37.7749 -122.4200,37.7749 -122.4200,37.7755 -122.4194,37.7755',
            'expected_legality': 'LEGAL',
            'category': 'Commercial'
        },
        {
            'name': 'Illegal Commercial Conversion',
            'description': 'Residential building illegally converted to commercial use without permits, zoning violation, inadequate parking, potential fire code issues',
            'coordinates': '-71.0589,42.3601 -71.0592,42.3601 -71.0592,42.3604 -71.0589,42.3604',
            'expected_legality': 'ILLEGAL',
            'category': 'Commercial'
        },

        # Industrial Constructions
        {
            'name': 'Manufacturing Facility',
            'description': 'Industrial manufacturing plant, approved industrial zoning, environmental permits obtained, within designated industrial park, pollution controls installed',
            'coordinates': '-83.0458,42.3314 -83.0465,42.3314 -83.0465,42.3320 -83.0458,42.3320',
            'expected_legality': 'LEGAL',
            'category': 'Industrial'
        },
        {
            'name': 'Unauthorized Warehouse',
            'description': 'Large warehouse constructed in agricultural zone without permits, environmental impact not assessed, potential groundwater contamination concerns',
            'coordinates': '-95.3698,29.7604 -95.3705,29.7604 -95.3705,29.7610 -95.3698,29.7610',
            'expected_legality': 'ILLEGAL',
            'category': 'Industrial'
        },

        # Infrastructure Projects
        {
            'name': 'Highway Bridge Construction',
            'description': 'Major highway bridge project, approved by transportation department, environmental impact statement completed, within right-of-way, structural permits granted',
            'coordinates': '-74.0060,40.7128 -74.0080,40.7128 -74.0080,40.7140 -74.0060,40.7140',
            'expected_legality': 'LEGAL',
            'category': 'Infrastructure'
        },
        {
            'name': 'Illegal Road Extension',
            'description': 'Unauthorized road extension through protected wetland area, no environmental permits, potential endangered species habitat destruction',
            'coordinates': '-81.3792,28.5383 -81.3800,28.5383 -81.3800,28.5390 -81.3792,28.5390',
            'expected_legality': 'ILLEGAL',
            'category': 'Infrastructure'
        },

        # Mixed-Use Developments
        {
            'name': 'Downtown Mixed-Use Tower',
            'description': '30-story mixed-use building with retail, office, and residential, approved downtown zoning, special height variance granted, comprehensive plan approved',
            'coordinates': '-87.6298,41.8781 -87.6305,41.8781 -87.6305,41.8788 -87.6298,41.8788',
            'expected_legality': 'LEGAL',
            'category': 'Mixed-Use'
        },
        {
            'name': 'Questionable Mixed Development',
            'description': 'Mixed-use development combining residential and commercial without proper zoning approval, partial permits obtained, environmental concerns with density',
            'coordinates': '-112.0740,33.4484 -112.0745,33.4484 -112.0745,33.4489 -112.0740,33.4489',
            'expected_legality': 'REQUIRES_INSPECTION',
            'category': 'Mixed-Use'
        }
    ]
    
    print(f"Testing {len(test_scenarios)} diverse construction scenarios across multiple locations...")
    print()

    # Group scenarios by category for better analysis
    category_stats = {}

    correct_predictions = 0
    total_predictions = len(test_scenarios)

    for i, scenario in enumerate(test_scenarios, 1):
        print(f"{i}. {scenario['name']}")
        print(f"   Description: {scenario['description']}")
        print(f"   Expected: {scenario['expected_legality']}")

        # Run analysis
        result = legal_engine.analyze_construction_compliance([scenario])

        actual_status = result['detailed_analysis'][0]['overall_status'].upper()
        confidence = result['detailed_analysis'][0]['compliance_score']

        print(f"   Predicted: {actual_status} ({confidence}%)")

        # Check if prediction matches expectation
        if actual_status == scenario['expected_legality']:
            print("   ✅ CORRECT PREDICTION")
            correct_predictions += 1
        else:
            print("   ❌ INCORRECT PREDICTION")

        # Show detailed analysis
        analysis = result['detailed_analysis'][0]
        print("   Analysis Details:")
        print(f"     Zoning: {analysis['zoning_analysis']['status']} ({analysis['zoning_analysis']['zoning_type']})")
        print(f"     Permits: {analysis['permit_analysis']['status']}")
        print(f"     Boundaries: {analysis['boundary_analysis']['status']}")
        print(f"     Environment: {analysis['environmental_analysis']['status']}")

        if analysis['recommendations']:
            print(f"     Recommendation: {analysis['recommendations'][0]}")

        print()

    # Calculate accuracy
    accuracy = (correct_predictions / total_predictions) * 100

    print("📊 ACCURACY ANALYSIS")
    print("=" * 60)
    print(f"Total Scenarios: {total_predictions}")
    print(f"Correct Predictions: {correct_predictions}")
    print(f"Accuracy Rate: {accuracy:.1f}%")
    print()

    # Explain the system's capabilities and limitations
    print("🎯 SYSTEM CAPABILITIES & LIMITATIONS")
    print("=" * 60)
    print("✅ WHAT THE SYSTEM CAN DETECT:")
    print("   • Zoning compliance based on construction type and description")
    print("   • Permit requirements and approval indicators")
    print("   • Boundary violations through geometric analysis")
    print("   • Environmental impact concerns")
    print("   • Construction type classification (academic, residential, etc.)")
    print()

    print("⚠️  CURRENT LIMITATIONS:")
    print("   • Uses rule-based analysis, not real municipal databases")
    print("   • Cannot access actual permit records or zoning maps")
    print("   • Geometric analysis is approximate, not precise GIS")
    print("   • Environmental assessment uses heuristics, not official EIA")
    print()

    print("🚀 TO IMPROVE ACCURACY:")
    print("   • Integrate with municipal GIS and permit databases")
    print("   • Add real zoning map overlays")
    print("   • Connect to environmental monitoring systems")
    print("   • Include historical construction data")
    print("   • Add satellite imagery analysis")
    print()

    print("💡 FOR COLLEGE SPECIFIC DETECTION:")
    print("   • Educational institution zoning rules")
    print("   • Campus boundary verification")
    print("   • Student housing permit requirements")
    print("   • Research facility environmental standards")
    print("   • Sports facility recreational zoning")
    print()

    return accuracy

def demonstrate_real_world_accuracy():
    """Demonstrate how the system performs with real-world data patterns"""
    print("🌍 REAL-WORLD ACCURACY DEMONSTRATION")
    print("=" * 60)

    # Simulate real college construction data patterns
    real_patterns = [
        "approved academic building permit",
        "student hostel construction",
        "sports complex development",
        "research laboratory facility",
        "library expansion project",
        "auditorium construction",
        "parking facility",
        "cafeteria building"
    ]

    print("Common college construction types and their typical legality status:")
    print()

    for pattern in real_patterns:
        # Create a sample construction with this pattern
        sample = {
            'name': f'Sample {pattern.title()}',
            'description': f'{pattern} with standard approvals and permits',
            'coordinates': '-74.0060,40.7128'
        }

        result = legal_engine.analyze_construction_compliance([sample])
        status = result['detailed_analysis'][0]['overall_status']
        confidence = result['detailed_analysis'][0]['compliance_score']

        legality_indicator = "🟢 LEGAL" if status == "legal" else "🟡 REQUIRES INSPECTION" if status == "requires_inspection" else "🔴 ILLEGAL"

        print(f"   {pattern.title()}: {legality_indicator} ({confidence}% confidence)")

    print()
    print("Note: These predictions are based on rule-based analysis of construction")
    print("descriptions and would be more accurate with real municipal data integration.")

if __name__ == "__main__":
    accuracy = test_comprehensive_construction_legality()
    demonstrate_real_world_accuracy()

    print("\n🎓 CONSTRUCTION LEGALITY DETECTION SUMMARY")
    print("=" * 60)
    print(f"Current System Accuracy: {accuracy:.1f}%")
    print("System provides realistic, rule-based legality assessment")
    print("Not 100% perfect, but not fake - based on construction analysis principles")
    print("Ready for mentor demonstration with clear accuracy metrics")
