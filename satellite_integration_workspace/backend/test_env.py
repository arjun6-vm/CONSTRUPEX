import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Check if OPENAI_API_KEY is set
api_key = os.getenv('OPENAI_API_KEY')
if api_key:
    print(f"✅ OPENAI_API_KEY is set (length: {len(api_key)})")
    print(f"Key starts with: {api_key[:10]}...")
    print(f"Key ends with: ...{api_key[-10:]}")
else:
    print("❌ OPENAI_API_KEY is not set")

# Test OpenAI import and basic functionality
try:
    import openai
    openai.api_key = api_key
    print("✅ OpenAI library imported successfully")
    print(f"OpenAI API key set: {openai.api_key is not None}")
except ImportError as e:
    print(f"❌ Failed to import OpenAI: {e}")
except Exception as e:
    print(f"❌ OpenAI error: {e}")
