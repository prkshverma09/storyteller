#!/usr/bin/env python3
"""
Test script for StoryTeller Narration Integration
Tests the complete story narration functionality with images and audio.
"""

import os
import sys
from pathlib import Path

# Add the src directory to the Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

def test_story_narration_integration():
    """Test the complete story narration integration."""

    print("🎬 Testing StoryTeller Narration Integration")
    print("=" * 50)

    # Test story
    test_story = """
    Princess Luna was exploring the enchanted forest when she discovered a
    glowing crystal cave. "What magic is this?" she whispered. A wise old
    owl appeared and said, "This crystal holds the power to save your kingdom,
    but only if you prove yourself worthy." Luna knew her greatest adventure
    was about to begin.
    """

    try:
        # Test image generation
        print("🎨 Testing image generation...")
        from storyteller.image_generator import StoryImageGenerator

        generator = StoryImageGenerator()
        scenes = generator.generate_story_images(test_story, max_images=3)

        if scenes:
            print(f"✅ Successfully generated {len(scenes)} scenes")
            for i, scene in enumerate(scenes, 1):
                print(f"   Scene {i}: {scene['scene_description']}")
                if scene.get('beginning_image_path'):
                    print(f"   - Beginning image: {scene['beginning_image_path']}")
                if scene.get('end_image_path'):
                    print(f"   - End image: {scene['end_image_path']}")
        else:
            print("❌ Failed to generate scenes")
            return False

        # Test script generation
        print("\n📝 Testing script generation...")
        from storyteller.example import convert_story_to_drama_script

        script = convert_story_to_drama_script(test_story)

        if script:
            print(f"✅ Successfully generated {len(script)} script lines")
            for i, entry in enumerate(script[:3], 1):  # Show first 3 lines
                print(f"   {i}. {entry['character']}: {entry['line'][:50]}...")
        else:
            print("❌ Failed to generate script")
            return False

        # Test audio generation
        print("\n🎵 Testing audio generation...")
        from storyteller.example import build_audio_drama

        success = build_audio_drama(drama_script=script)

        if success:
            print("✅ Successfully generated audio drama")
            if os.path.exists("final_drama.wav"):
                file_size = os.path.getsize("final_drama.wav") / (1024 * 1024)
                print(f"   - Audio file size: {file_size:.2f} MB")
        else:
            print("❌ Failed to generate audio")
            return False

        # Test web app integration
        print("\n🌐 Testing web app integration...")

        # Check if web app files exist
        webapp_files = ["storyteller_webapp.py", "run_webapp.py"]
        for file in webapp_files:
            if os.path.exists(file):
                print(f"✅ {file} exists")
            else:
                print(f"❌ {file} missing")
                return False

        print("\n🎉 All tests passed! Story narration integration is working.")
        print("\n📱 To run the web app:")
        print("   python run_webapp.py")
        print("\n🎬 To test the narration feature:")
        print("   1. Start the web app")
        print("   2. Enter a story")
        print("   3. Click '🎬 View Narration'")
        print("   4. Experience the immersive story with synchronized images and audio!")

        return True

    except Exception as e:
        print(f"❌ Test failed with error: {e}")
        return False

def check_api_keys():
    """Check if required API keys are available."""

    print("🔑 Checking API keys...")

    required_keys = {
        "GOOGLE_API_KEY": "Google Gemini API",
        "DEEPGRAM_API_KEY": "Deepgram TTS API",
        "MINIMAX_API_KEY": "Hailou AI Image Generation API"
    }

    missing_keys = []

    for key, description in required_keys.items():
        if os.getenv(key):
            print(f"✅ {description}: Available")
        else:
            print(f"❌ {description}: Missing")
            missing_keys.append(key)

    if missing_keys:
        print(f"\n⚠️ Missing API keys: {', '.join(missing_keys)}")
        print("Please set these environment variables or add them to your .env file")
        return False

    return True

if __name__ == "__main__":
    print("🧪 StoryTeller Narration Integration Test")
    print("=" * 50)

    # Check API keys first
    if not check_api_keys():
        print("\n❌ Cannot run tests without API keys")
        sys.exit(1)

    # Run integration test
    success = test_story_narration_integration()

    if success:
        print("\n✅ Integration test completed successfully!")
        sys.exit(0)
    else:
        print("\n❌ Integration test failed!")
        sys.exit(1)
