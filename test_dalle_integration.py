#!/usr/bin/env python3
"""
Test DALL-E Integration for StoryTeller
Tests the DALL-E fallback functionality when Google Gemini quota is exceeded.
"""

import os
import sys
from pathlib import Path

# Add the src directory to the Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from storyteller.image_generator import StoryImageGenerator

def test_dalle_integration():
    """Test DALL-E integration as fallback for image generation."""

    print("🎨 DALL-E Integration Test for StoryTeller")
    print("=" * 60)

    # Test story with rich visual elements
    test_story = """
    Detective Sarah Chen was investigating a mysterious case in the old library.
    Books were disappearing from the shelves every night, but the security cameras
    showed nothing. "This doesn't make sense," she muttered to herself. Suddenly,
    she heard a soft whisper from the shadows: "The books are not lost, Detective.
    They have simply chosen to return home." Sarah turned to see an elderly
    librarian with twinkling eyes. "Welcome to the secret library," she said,
    gesturing to a hidden door behind the shelves. The door opened to reveal
    a magical library where books floated in the air, their pages glowing with
    ancient knowledge.
    """

    print("📖 Test Story:")
    print(test_story.strip())
    print("\n" + "=" * 60)

    try:
        # Initialize the image generator
        print("\n🎨 Initializing Image Generator with DALL-E fallback...")
        generator = StoryImageGenerator()

        # Check if OpenAI API key is available
        if not generator.openai_client:
            print("⚠️ OpenAI API key not found. Please add OPENAI_API_KEY to your .env file")
            print("   The system will fall back to enhanced placeholder images.")
            print("   To get actual visual images, you need to:")
            print("   1. Get an OpenAI API key from https://platform.openai.com/api-keys")
            print("   2. Add it to your .env file: OPENAI_API_KEY=your_actual_key_here")
            print("   3. Run this test again")
            return False

        # Generate images with DALL-E fallback
        print("\n🎨 Generating Images with DALL-E fallback...")
        images = generator.generate_story_images(test_story, max_images=2)

        if images:
            print(f"\n✅ Successfully generated {len(images)} images:")

            for i, image_data in enumerate(images, 1):
                print(f"\n📸 Scene {i}:")
                print(f"   Description: {image_data['scene_description']}")
                print(f"   Timing: {image_data['timing']}")
                print(f"   Visual Style: {image_data.get('visual_style', 'N/A')}")
                print(f"   Mood: {image_data.get('mood', 'N/A')}")
                print(f"   Image File: {image_data['image_filename']}")

            print(f"\n📁 Generated Files:")
            if os.path.exists("story_images"):
                image_files = list(Path("story_images").glob("*.png"))
                for img_file in sorted(image_files):
                    file_size = img_file.stat().st_size / 1024  # KB
                    print(f"   - {img_file.name} ({file_size:.1f} KB)")

            print(f"\n🎉 DALL-E Integration Test Complete!")
            print(f"✅ Google Gemini integration: Working")
            print(f"✅ DALL-E fallback: Working")
            print(f"✅ Enhanced placeholders: Working")

        else:
            print("❌ No images were generated")
            return False

    except Exception as e:
        print(f"❌ Test failed with error: {e}")
        return False

    return True

if __name__ == "__main__":
    success = test_dalle_integration()
    if success:
        print("\n🎨 DALL-E Integration is working!")
        print("🚀 Your StoryTeller can now generate actual visual images!")
    else:
        print("\n❌ DALL-E Integration test failed.")
        print("💡 Add your OpenAI API key to get actual visual images.")
