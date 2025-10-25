#!/usr/bin/env python3
"""
Test script for real ElevenLabs integration using MCP tools.
This script tests a single line with emotion analysis and SSML.
"""

import os
import sys
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from storyteller.emotion_analyzer import EmotionAnalyzer
from storyteller.ssml_generator import SSMLGenerator
from storyteller.elevenlabs_tts import ElevenLabsTTS

def test_single_line():
    """Test a single line with emotion analysis and ElevenLabs TTS."""

    print("🎭 Testing Single Line with ElevenLabs")
    print("=" * 50)

    # Test line
    test_line = "Hello there! I'm so excited to meet you!"
    character = "TEST_CHARACTER"

    print(f"Test line: '{test_line}'")
    print(f"Character: {character}")

    # Step 1: Analyze emotion
    print("\n🎭 Analyzing emotion...")
    emotion_analyzer = EmotionAnalyzer()
    emotion_data = emotion_analyzer.analyze_dialogue_emotion(test_line, character)

    print(f"Primary emotion: {emotion_data['primary_emotion']}")
    print(f"Intensity: {emotion_data['intensity']}")
    print(f"Confidence: {emotion_data['confidence']}")

    # Step 2: Generate SSML
    print("\n🎭 Generating SSML...")
    ssml_generator = SSMLGenerator()
    ssml_text = ssml_generator.generate_ssml_tags(test_line, emotion_data)

    print(f"SSML text: {ssml_text}")

    # Step 3: Generate audio with ElevenLabs
    print("\n🎤 Generating audio with ElevenLabs...")
    tts_engine = ElevenLabsTTS()

    # Use a default voice
    voice_id = "21m00Tcm4TlvDq8ikWAM"  # Rachel
    output_path = "test_single_line.wav"

    success = tts_engine.generate_audio(
        text=ssml_text,
        voice_id=voice_id,
        emotion_data=emotion_data,
        output_path=output_path
    )

    if success:
        print(f"✅ Successfully generated audio: {output_path}")
        print(f"📁 File size: {os.path.getsize(output_path)} bytes")
    else:
        print("❌ Failed to generate audio")

    return success

if __name__ == "__main__":
    try:
        success = test_single_line()
        if success:
            print("\n🎉 Test completed successfully!")
        else:
            print("\n❌ Test failed!")
    except Exception as e:
        print(f"❌ Error during test: {e}")
        import traceback
        traceback.print_exc()
