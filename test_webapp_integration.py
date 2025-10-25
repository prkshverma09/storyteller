#!/usr/bin/env python3
"""
Test script to verify ElevenLabs integration in Streamlit web app
"""

import os
import sys
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

def test_webapp_imports():
    """Test that all web app imports work correctly."""

    print("🧪 Testing Streamlit Web App Integration")
    print("=" * 50)

    try:
        # Test main web app imports
        print("📦 Testing main web app imports...")
        from storyteller_webapp import check_api_keys, get_audio_file_download_link
        print("✅ Main web app imports successful")

        # Test API key checking
        print("\n🔑 Testing API key checking...")
        google_key, deepgram_key, elevenlabs_key = check_api_keys()
        print(f"Google API Key: {'✅ Found' if google_key else '❌ Missing'}")
        print(f"Deepgram API Key: {'✅ Found' if deepgram_key else '❌ Missing'}")
        print(f"ElevenLabs API Key: {'✅ Found' if elevenlabs_key else '❌ Missing'}")

        # Test ElevenLabs modules
        print("\n🎤 Testing ElevenLabs modules...")
        from storyteller.emotion_analyzer import EmotionAnalyzer
        from storyteller.ssml_generator import SSMLGenerator
        from storyteller.elevenlabs_tts import ElevenLabsTTS
        print("✅ ElevenLabs modules imported successfully")

        # Test main pipeline
        print("\n🎭 Testing main pipeline...")
        from storyteller.example import build_audio_drama
        print("✅ Main pipeline imported successfully")

        print(f"\n🎉 All web app integration tests passed!")
        print(f"📱 You can now run the web app with: streamlit run app.py")

        return True

    except Exception as e:
        print(f"❌ Error during web app integration test: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_webapp_imports()
    if success:
        print(f"\n✅ Web app integration test completed successfully!")
    else:
        print(f"\n❌ Web app integration test failed!")
