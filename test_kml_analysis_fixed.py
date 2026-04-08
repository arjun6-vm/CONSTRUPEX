#!/usr/bin/env python3
"""
Test script for KML compliance and legality assessment
"""

import os
import json
from datetime import datetime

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

def test_kml_analysis():
    """Test the KML analysis function"""
    print("🧪 Testing KML Compliance and Legality Assessment")
    print("=" * 60)

    try:
        # Import the analysis function
        from backend.legal_compliance import analyze_kml_compliance

        print("✅ Successfully imported analyze_kml_compliance function")
    
        # Test with sample data
        print("\n📊 Testing with sample KML data...")
        result = analyze_kml_compliance(sample_kml_data)

        if 'error' in result:
            print(f"❌ Analysis failed: {result['error']}")
            return False

        # Display results
        assessment = result.get('assessment', {})
        print("\n📈 Analysis Results:")
        print(f"   Total Constructions: {assessment.get('total_constructions', 0)}")
        print(f"   Legal Constructions: {assessment.get('legal_constructions', 0)}")
        print(f"   Illegal Constructions: {assessment.get('illegal_constructions', 0)}")
        print(f"   Compliance Rate: {assessment.get('compliance_rate', 0)}%")
        print(f"   Risk Level: {assessment.get('risk_level', 'Unknown')}")
        print(f"   Confidence Score: {assessment.get('confidence_score', 0)}")
        print(f"   Analysis Method: {result.get('analysis_method', 'Unknown')}")

        # Display recommendations
        recommendations = assessment.get('recommendations', [])
        if recommendations:
            print("\n📋 Recommendations:")
            for i, rec in enumerate(recommendations, 1):
                print(f"   {i}. {rec.get('name', 'Unknown')}: {rec.get('status', 'unknown').upper()}")
                print(f"      Reason: {rec.get('reason', 'No reason provided')}")
                print(f"      Recommendation: {rec.get('recommendation', 'No recommendation provided')}")

        print("\n✅ KML Analysis Test Completed Successfully!")
        return True

    except ImportError as e:
        print(f"❌ Import Error: {e}")
        print("💡 Make sure you're running this from the project root directory")
        return False
    except Exception as e:
        print(f"❌ Test Failed: {e}")
        return False

def test_openai_integration():
    """Test OpenAI integration"""
    print("\n🔧 Testing OpenAI Integration")
    print("=" * 40)

    try:
        import openai
        from langchain_openai import OpenAIEmbeddings, ChatOpenAI

        # Check if API key is set
        api_key = os.getenv('OPENAI_API_KEY', '')
        if not api_key:
            print("❌ OPENAI_API_KEY environment variable not set")
            return False

        print("✅ OpenAI API key is set")

        # Test embeddings
        embeddings = OpenAIEmbeddings(api_key=api_key)
        test_text = ["This is a test for construction compliance analysis"]
        try:
            embedding = embeddings.embed_query(test_text[0])
            print(f"✅ OpenAI Embeddings working (dimension: {len(embedding)})")
        except Exception as e:
            print(f"❌ OpenAI Embeddings failed: {e}")
            return False

        # Test ChatGPT
        llm = ChatOpenAI(model_name="gpt-3.5-turbo", api_key=api_key)
        try:
            response = llm.predict("Hello, test message for construction analysis")
            print("✅ ChatGPT integration working")
        except Exception as e:
            print(f"❌ ChatGPT integration failed: {e}")
            return False

        print("✅ OpenAI Integration Test Completed Successfully!")
        return True

    except ImportError as e:
        print(f"❌ Import Error: {e}")
        print("💡 Install required packages: pip install langchain langchain-openai openai")
        return False
    except Exception as e:
        print(f"❌ OpenAI Test Failed: {e}")
        return False

if __name__ == "__main__":
    print("🚀 Starting KML Analysis Tests")
    print("=" * 60)

    # Test OpenAI integration first
    openai_ok = test_openai_integration()

    # Test KML analysis
    kml_ok = test_kml_analysis()

    # Summary
    print("\n" + "=" * 60)
    print("📊 Test Summary:")
    print(f"   OpenAI Integration: {'✅ PASS' if openai_ok else '❌ FAIL'}")
    print(f"   KML Analysis: {'✅ PASS' if kml_ok else '❌ FAIL'}")

    if openai_ok and kml_ok:
        print("\n🎉 All tests passed! The AI-powered KML compliance assessment is ready.")
    else:
        print("\n⚠️  Some tests failed. Please check the errors above and fix any issues.")
        if not openai_ok:
            print("💡 Make sure OPENAI_API_KEY is set in your environment variables")
        if not kml_ok:
            print("💡 Check that all required packages are installed and the backend is properly configured")
