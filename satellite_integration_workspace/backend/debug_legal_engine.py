#!/usr/bin/env python3
"""
Debug script for legal compliance engine
"""

from legal_compliance import legal_engine

# Mock KML data for testing
sample_kml_data = {
    'total_placemarks': 3,
    'placemarks': [
        {
            'name': 'Residential Building A',
            'description': 'Approved residential construction with valid permit',
            'coordinates': '-74.0060,40.7128',
            'geometry_type': 'Polygon'
        },
        {
            'name': 'Commercial Complex B',
            'description': 'Unauthorized commercial development in residential zone',
            'coordinates': '-74.0065,40.7125',
            'geometry_type': 'Polygon'
        },
        {
            'name': 'Public Park C',
            'description': 'Government approved park development',
            'coordinates': '-74.0055,40.7130',
            'geometry_type': 'Point'
        }
    ],
    'content': '''<?xml version="1.0" encoding="UTF-8"?>
<kml xmlns="http://www.opengis.net/kml/2.2">
  <Document>
    <Placemark>
      <name>Residential Building A</name>
      <description>Approved residential construction with valid permit</description>
      <Point>
        <coordinates>-74.0060,40.7128</coordinates>
      </Point>
    </Placemark>
    <Placemark>
      <name>Commercial Complex B</name>
      <description>Unauthorized commercial development in residential zone</description>
      <Point>
        <coordinates>-74.0065,40.7125</coordinates>
      </Point>
    </Placemark>
    <Placemark>
      <name>Public Park C</name>
      <description>Government approved park development</description>
      <Point>
        <coordinates>-74.0055,40.7130</coordinates>
      </Point>
    </Placemark>
  </Document>
</kml>'''
}

def debug_legal_engine():
    print("🔧 Debugging Legal Compliance Engine")
    print("=" * 50)

    placemarks = sample_kml_data.get('placemarks', [])
    print(f"Input placemarks: {len(placemarks)}")

    for i, p in enumerate(placemarks):
        print(f"  {i+1}. {p.get('name')} - {p.get('description')}")

    try:
        result = legal_engine.analyze_construction_compliance(placemarks)
        print(f"\nResult keys: {list(result.keys())}")
        print(f"Total constructions: {result.get('total_constructions', 0)}")
        print(f"Legal constructions: {result.get('legal_constructions', 0)}")
        print(f"Illegal constructions: {result.get('illegal_constructions', 0)}")

        if 'detailed_analysis' in result:
            print(f"\nDetailed analysis for {len(result['detailed_analysis'])} constructions:")
            for i, analysis in enumerate(result['detailed_analysis']):
                print(f"  Construction {i+1}: {analysis.get('name')} - Status: {analysis.get('overall_status')}")

    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    debug_legal_engine()
