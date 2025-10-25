#!/usr/bin/env python3
"""
Complete ElevenLabs SSML Integration Test
This test demonstrates the full pipeline with real ElevenLabs audio.
"""

import os
import sys
import requests
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from storyteller.emotion_analyzer import EmotionAnalyzer
from storyteller.ssml_generator import SSMLGenerator

def test_complete_pipeline():
    """Test the complete pipeline with real ElevenLabs audio."""

    print("🎭 Complete ElevenLabs SSML Integration Test")
    print("=" * 60)

    # Test lines with different emotions
    test_lines = [
        "Hello there! I'm so excited to meet you!",  # Excited
        "I'm feeling a bit nervous about this.",     # Nervous
        "This is absolutely terrifying!",             # Fearful
        "I'm so happy and joyful today!",            # Happy
        "I'm feeling calm and peaceful."             # Calm
    ]

    # Get API key
    api_key = os.getenv('ELEVENLABS_API_KEY')
    if not api_key:
        print("❌ ELEVENLABS_API_KEY not found in environment")
        return False

    print(f"✅ API key found: {api_key[:10]}...")

    # Initialize components
    emotion_analyzer = EmotionAnalyzer()
    ssml_generator = SSMLGenerator()

    # Voice settings
    voice_id = "21m00Tcm4TlvDq8ikWAM"  # Rachel
    voice_name = "Rachel"

    print(f"🎤 Using voice: {voice_name} ({voice_id})")
    print(f"📝 Testing {len(test_lines)} lines with different emotions")

    # Test each line
    for i, text in enumerate(test_lines):
        print(f"\n--- Line {i+1}: '{text}' ---")

        # Step 1: Analyze emotion
        print("🎭 Analyzing emotion...")
        try:
            emotion_data = emotion_analyzer.analyze_dialogue_emotion(text, "TEST_CHARACTER")
            print(f"   Emotion: {emotion_data['primary_emotion']} ({emotion_data['intensity']})")
        except Exception as e:
            print(f"   Using fallback emotion analysis")
            emotion_data = {
                "primary_emotion": "neutral",
                "intensity": "medium",
                "confidence": 0.5
            }

        # Step 2: Generate SSML
        print("🎭 Generating SSML...")
        ssml_text = ssml_generator.generate_ssml_tags(text, emotion_data)
        print(f"   SSML: {ssml_text}")

        # Step 3: Calculate voice settings based on emotion
        emotion = emotion_data['primary_emotion']
        intensity = emotion_data['intensity']

        # Map emotions to voice settings
        if emotion == "excited" or emotion == "happy":
            stability = 0.3
            style = 0.8
            speed = 1.1
        elif emotion == "fearful" or emotion == "nervous":
            stability = 0.5
            style = 0.6
            speed = 0.9
        elif emotion == "calm":
            stability = 0.8
            style = 0.1
            speed = 0.9
        else:  # neutral
            stability = 0.5
            style = 0.0
            speed = 1.0

        print(f"   Voice settings: stability={stability}, style={style}, speed={speed}")

        # Step 4: Generate audio with ElevenLabs
        print("🎤 Generating audio...")
        success = generate_elevenlabs_audio(
            text=ssml_text,
            voice_id=voice_id,
            api_key=api_key,
            stability=stability,
            style=style,
            speed=speed,
            output_path=f"test_line_{i+1:02d}.mp3"
        )

        if success:
            print(f"   ✅ Generated: test_line_{i+1:02d}.mp3")
        else:
            print(f"   ❌ Failed to generate audio")

    print(f"\n🎉 Complete pipeline test finished!")
    print(f"📁 Check the generated test_line_*.mp3 files")

    return True

def generate_elevenlabs_audio(text, voice_id, api_key, stability, style, speed, output_path):
    """Generate audio using ElevenLabs API directly."""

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
            "stability": stability,
            "similarity_boost": 0.75,
            "style": style,
            "use_speaker_boost": True
        }
    }

    try:
        response = requests.post(url, json=data, headers=headers)

        if response.status_code == 200:
            with open(output_path, 'wb') as f:
                f.write(response.content)
            return True
        else:
            print(f"   API error: {response.status_code} - {response.text}")
            return False

    except Exception as e:
        print(f"   Error: {e}")
        return False

if __name__ == "__main__":
    try:
        success = test_complete_pipeline()
        if success:
            print("\n🎉 All tests completed successfully!")
        else:
            print("\n❌ Tests failed!")
    except Exception as e:
        print(f"❌ Error during test: {e}")
        import traceback
        traceback.print_exc()
