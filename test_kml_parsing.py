#!/usr/bin/env python3
"""
Test KML parsing functionality
"""

import xml.etree.ElementTree as ET
import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), 'backend')))
from app import parse_kml_content

def test_kml_parsing():
    """Test KML parsing with the same content used in integration test"""
    print("Testing KML Parsing")
    print("=" * 30)

    # Same KML content as in the integration test
    kml_content = '''<?xml version="1.0" encoding="UTF-8"?>
<kml xmlns="http://www.opengis.net/kml/2.2">
  <Document>
    <name>Test Constructions</name>
    <Placemark>
      <name>Legal Residential Building</name>
      <description>Approved residential construction with valid permit</description>
      <Point>
        <coordinates>-74.0060,40.7128</coordinates>
      </Point>
    </Placemark>
    <Placemark>
      <name>Illegal Commercial Building</name>
      <description>Unauthorized commercial development without permit</description>
      <Point>
        <coordinates>-74.0065,40.7125</coordinates>
      </Point>
    </Placemark>
    <Placemark>
      <name>High-Rise Construction</name>
      <description>15 story building requiring special permits</description>
      <Point>
        <coordinates>-74.0055,40.7130</coordinates>
      </Point>
    </Placemark>
  </Document>
</kml>'''

    # Save to temporary file
    temp_kml_path = "temp_test_parsing.kml"
    with open(temp_kml_path, 'w') as f:
        f.write(kml_content)

    # Test parsing
    try:
        result = parse_kml_content(temp_kml_path)
        print("KML Parsing Result:")
        print(f"  Total placemarks: {result.get('total_placemarks', 0)}")

        if 'placemarks' in result:
            print(f"  Placemarks found: {len(result['placemarks'])}")
            for i, placemark in enumerate(result['placemarks'], 1):
                print(f"    {i}. {placemark.get('name', 'Unknown')}")
                print(f"       Description: {placemark.get('description', 'None')}")
                print(f"       Coordinates: {placemark.get('coordinates', 'None')}")
                print(f"       Geometry: {placemark.get('geometry_type', 'Unknown')}")
        else:
            print("  No placemarks found in result")

        if 'error' in result:
            print(f"  Error: {result['error']}")

    except Exception as e:
        print(f"✗ KML parsing failed with exception: {e}")

    # Clean up
    import os
    if os.path.exists(temp_kml_path):
        os.remove(temp_kml_path)

    print("\nTesting with existing sample KML file")
    print("-" * 40)

    # Test with the existing sample.kml file
    sample_kml_path = "test_sample.kml"
    if os.path.exists(sample_kml_path):
        try:
            result = parse_kml_content(sample_kml_path)
            print("Sample KML Parsing Result:")
            print(f"  Total placemarks: {result.get('total_placemarks', 0)}")

            if 'placemarks' in result:
                print(f"  Placemarks found: {len(result['placemarks'])}")
                for i, placemark in enumerate(result['placemarks'][:3], 1):  # Show first 3
                    print(f"    {i}. {placemark.get('name', 'Unknown')}")
            else:
                print("  No placemarks found in result")

            if 'error' in result:
                print(f"  Error: {result['error']}")

        except Exception as e:
            print(f"✗ Sample KML parsing failed: {e}")
    else:
        print("  Sample KML file not found")

if __name__ == "__main__":
    test_kml_parsing()
