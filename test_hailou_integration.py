#!/usr/bin/env python3
"""
Test script for Hailou AI (MiniMax) integration with StoryTeller
Tests the new image generation capabilities with scene coherence and character consistency.
"""

import os
import sys
from pathlib import Path

# Add the src directory to the path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from storyteller.image_generator import StoryImageGenerator

def test_hailou_integration():
    """Test the Hailou AI integration with a sample story."""

    # Sample story for testing
    test_story = """
    Princess Luna was exploring the enchanted forest when she discovered a
    glowing crystal cave. "What magic is this?" she whispered. A wise old
    owl appeared and said, "This crystal holds the power to save your kingdom,
    but only if you prove yourself worthy." Luna knew her greatest adventure
    was about to begin.

    She reached out to touch the crystal, and suddenly the cave filled with
    brilliant light. The owl transformed into a majestic phoenix, and Luna
    felt ancient magic coursing through her veins. "You have been chosen,"
    the phoenix said, "Now you must journey to the Crystal Palace and face
    the Shadow King who threatens our realm."

    Luna emerged from the cave transformed, her simple dress now shimmering
    with starlight. She looked up at the night sky and saw the Crystal Palace
    floating among the clouds. With determination in her heart, she began her
    journey to save her kingdom.
    """

    print("🎨 Testing Hailou AI Integration with StoryTeller")
    print("=" * 60)

    try:
        # Check if MINIMAX_API_KEY is available
        if not os.getenv("MINIMAX_API_KEY"):
            print("❌ MINIMAX_API_KEY environment variable is required")
            print("Please add your MiniMax API key to the .env file")
            return False

        if not os.getenv("GOOGLE_API_KEY"):
            print("❌ GOOGLE_API_KEY environment variable is required")
            print("Please add your Google API key to the .env file")
            return False

        # Initialize the image generator
        print("🔧 Initializing StoryImageGenerator with Hailou AI...")
        generator = StoryImageGenerator()

        # Generate images for the story
        print(f"\n📖 Processing story: {test_story[:100]}...")
        images = generator.generate_story_images(test_story, max_images=3)

        if images:
            total_images = sum(1 for scene in images for img_type in ['beginning', 'end'] if scene.get(f'{img_type}_image_filename'))
            print(f"\n✅ Successfully generated {total_images} images across {len(images)} scenes:")

            for i, image_data in enumerate(images, 1):
                print(f"\n📸 Scene {i}: {image_data['scene_description']}")
                print(f"   🎬 Beginning Image: {image_data.get('beginning_image_filename', 'N/A')}")
                print(f"   🎬 End Image: {image_data.get('end_image_filename', 'N/A')}")
                print(f"   ⏰ Timing: {image_data['timing']}")
                print(f"   🎨 Style: {image_data.get('visual_style', 'N/A')}")
                print(f"   😊 Mood: {image_data.get('mood', 'N/A')}")
                print(f"   🔑 Elements: {', '.join(image_data.get('key_elements', []))}")

                if image_data.get('scene_progression'):
                    print(f"   📈 Progression: {image_data['scene_progression']}")

                if image_data.get('character_descriptions'):
                    print(f"   👥 Characters: {', '.join(image_data['character_descriptions'].keys())}")

            # Show character references if any were created
            if generator.character_references:
                print(f"\n🎭 Character References Created:")
                for char_name, ref_url in generator.character_references.items():
                    print(f"   - {char_name}: Reference URL available")

            print(f"\n📁 Images saved to: story_images/")
            return True
        else:
            print("❌ No images were generated")
            return False

    except Exception as e:
        print(f"❌ Test failed with error: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_character_consistency():
    """Test character consistency features."""

    print("\n🎭 Testing Character Consistency Features")
    print("=" * 50)

    try:
        generator = StoryImageGenerator()

        # Test character reference creation
        char_name = "Princess Luna"
        char_description = """
        Princess Luna is a young, brave princess with long silver hair and bright blue eyes.
        She wears a flowing white dress with silver trim and carries herself with grace and determination.
        Her skin is fair and she has a kind but strong expression.
        """

        print(f"Creating character reference for {char_name}...")
        char_ref_path = generator.establish_character_reference(char_name, char_description)

        if char_ref_path:
            print(f"✅ Character reference created: {char_ref_path}")
            return True
        else:
            print("❌ Failed to create character reference")
            return False

    except Exception as e:
        print(f"❌ Character consistency test failed: {e}")
        return False

if __name__ == "__main__":
    print("🚀 Starting Hailou AI Integration Tests")
    print("=" * 60)

    # Test 1: Basic integration
    success1 = test_hailou_integration()

    # Test 2: Character consistency
    success2 = test_character_consistency()

    print("\n" + "=" * 60)
    print("📊 Test Results:")
    print(f"   Hailou AI Integration: {'✅ PASSED' if success1 else '❌ FAILED'}")
    print(f"   Character Consistency: {'✅ PASSED' if success2 else '❌ FAILED'}")

    if success1 and success2:
        print("\n🎉 All tests passed! Hailou AI integration is working correctly.")
    else:
        print("\n⚠️ Some tests failed. Please check the error messages above.")
