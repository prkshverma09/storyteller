#!/usr/bin/env python3
"""
Direct ElevenLabs API test (bypassing MCP wrapper).
This tests the actual ElevenLabs API with your API key.
"""

import os
import sys
import requests
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def test_direct_elevenlabs():
    """Test ElevenLabs API directly."""

    print("🎤 Testing Direct ElevenLabs API")
    print("=" * 40)

    # Get API key
    api_key = os.getenv('ELEVENLABS_API_KEY')
    if not api_key:
        print("❌ ELEVENLABS_API_KEY not found in environment")
        return False

    print(f"✅ API key found: {api_key[:10]}...")

    # Test text
    text = "Hello there! I'm so excited to meet you!"
    voice_id = "21m00Tcm4TlvDq8ikWAM"  # Rachel

    print(f"Text: '{text}'")
    print(f"Voice ID: {voice_id}")

    # ElevenLabs API endpoint
    url = f"https://api.elevenlabs.io/v1/text-to-speech/{voice_id}"

    headers = {
        "Accept": "audio/mpeg",
        "Content-Type": "application/json",
        "xi-api-key": api_key
    }

    data = {
        "text": text,
        "model_id": "eleven_turbo_v2_5",
        "voice_settings": {
            "stability": 0.5,
            "similarity_boost": 0.75,
            "style": 0.0,
            "use_speaker_boost": True
        }
    }

    try:
        print("\n🎤 Calling ElevenLabs API...")
        response = requests.post(url, json=data, headers=headers)

        if response.status_code == 200:
            # Save the audio
            output_path = "test_direct_elevenlabs.mp3"
            with open(output_path, 'wb') as f:
                f.write(response.content)

            print(f"✅ Successfully generated audio: {output_path}")
            print(f"📁 File size: {len(response.content)} bytes")
            return True
        else:
            print(f"❌ API call failed: {response.status_code}")
            print(f"Response: {response.text}")
            return False

    except Exception as e:
        print(f"❌ Error calling ElevenLabs API: {e}")
        return False

if __name__ == "__main__":
    try:
        success = test_direct_elevenlabs()
        if success:
            print("\n🎉 Direct API test completed successfully!")
        else:
            print("\n❌ Direct API test failed!")
    except Exception as e:
        print(f"❌ Error during test: {e}")
        import traceback
        traceback.print_exc()
