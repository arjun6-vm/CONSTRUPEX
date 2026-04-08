#!/usr/bin/env python3
"""
Test script to check available imports from langchain_core
"""

try:
    from langchain_core.output_parsers import PydanticOutputParser
    print("✅ PydanticOutputParser imported successfully")
except ImportError as e:
    print(f"❌ PydanticOutputParser import failed: {e}")

try:
    from langchain_core.output_parsers import BaseOutputParser
    print("✅ BaseOutputParser imported successfully")
except ImportError as e:
    print(f"❌ BaseOutputParser import failed: {e}")

try:
    from langchain.output_parsers import PydanticOutputParser
    print("✅ PydanticOutputParser from langchain imported successfully")
except ImportError as e:
    print(f"❌ PydanticOutputParser from langchain import failed: {e}")

try:
    from langchain_core.pydantic_v1 import BaseModel
    print("✅ BaseModel from pydantic_v1 imported successfully")
except ImportError as e:
    print(f"❌ BaseModel from pydantic_v1 import failed: {e}")

try:
    from pydantic import BaseModel
    print("✅ BaseModel from pydantic imported successfully")
except ImportError as e:
    print(f"❌ BaseModel from pydantic import failed: {e}")

# Check what's available in output_parsers
try:
    import langchain_core.output_parsers as parsers
    print(f"Available in langchain_core.output_parsers: {dir(parsers)}")
except Exception as e:
    print(f"❌ Could not list output_parsers: {e}")
