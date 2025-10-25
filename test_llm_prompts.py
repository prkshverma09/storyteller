#!/usr/bin/env python3
"""
Test script for LLM-generated prompts with Hailou AI
Tests the new LLM-powered prompt generation for better scene images.
"""

import os
import sys
from pathlib import Path

# Add the src directory to the path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from storyteller.image_generator import StoryImageGenerator

def test_llm_prompt_generation():
    """Test LLM-generated prompts for scene images."""

    print("🤖 Testing LLM-Generated Prompts for Hailou AI")
    print("=" * 60)

    try:
        # Check environment variables
        if not os.getenv("MINIMAX_API_KEY"):
            print("❌ MINIMAX_API_KEY environment variable is required")
            return False

        if not os.getenv("GOOGLE_API_KEY"):
            print("❌ GOOGLE_API_KEY environment variable is required")
            return False

        # Initialize the image generator
        print("🔧 Initializing StoryImageGenerator...")
        generator = StoryImageGenerator()

        # Test story with clear visual elements
        test_story = """
        Princess Luna was exploring the enchanted forest when she discovered a
        glowing crystal cave. The cave entrance shimmered with blue light, and
        ancient runes were carved into the stone walls. She cautiously stepped
        inside, her silver dress catching the magical glow. A wise old owl
        perched on a crystal formation, its golden eyes watching her intently.
        """

        print(f"\n📖 Processing test story...")
        print(f"Story: {test_story.strip()}")

        # Generate images using LLM prompts
        print(f"\n🎨 Generating images with LLM-powered prompts...")
        images = generator.generate_story_images(test_story, max_images=2)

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

            # Show character references if any were created
            if generator.character_references:
                print(f"\n🎭 Character References Created:")
                for char_name, ref_url in generator.character_references.items():
                    print(f"   - {char_name}: Reference URL available")

            print(f"\n📁 Images saved to: story_images/")

            # Check if images are actual images (not placeholders)
            print(f"\n🔍 Checking image quality...")
            for scene in images:
                for img_type in ['beginning', 'end']:
                    filename = scene.get(f'{img_type}_image_filename')
                    if filename:
                        image_path = Path("story_images") / filename
                        if image_path.exists():
                            file_size = image_path.stat().st_size
                            if file_size > 100000:  # Larger than 100KB indicates real image
                                print(f"   ✅ {filename}: Real image ({file_size:,} bytes)")
                            else:
                                print(f"   ⚠️ {filename}: Placeholder image ({file_size:,} bytes)")

            return True
        else:
            print("❌ No images were generated")
            return False

    except Exception as e:
        print(f"❌ Test failed with error: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_single_llm_prompt():
    """Test generating a single LLM prompt."""

    print("\n🤖 Testing Single LLM Prompt Generation")
    print("=" * 50)

    try:
        generator = StoryImageGenerator()

        # Create test scene data
        scene_data = {
            'scene_description': 'Princess Luna discovers a glowing crystal cave in the enchanted forest',
            'timing': 'beginning',
            'key_elements': ['Princess Luna', 'Crystal Cave', 'Enchanted Forest', 'Glowing Light'],
            'visual_style': 'fantasy art',
            'mood': 'mysterious'
        }

        story_context = {
            'genre': 'fantasy',
            'setting': 'enchanted forest',
            'color_palette': 'vibrant',
            'time_period': 'medieval'
        }

        character_descriptions = {
            'Princess Luna': 'Young princess with silver hair, blue eyes, wearing a flowing white dress'
        }

        print("🎨 Generating LLM prompt...")
        llm_prompt = generator._generate_llm_prompt(
            scene_data, story_context, character_descriptions, "beginning"
        )

        print(f"✅ Generated prompt ({len(llm_prompt)} characters):")
        print(f"📝 {llm_prompt}")

        # Test the prompt with Hailou AI
        print(f"\n🚀 Testing prompt with Hailou AI...")
        result = generator.generate_image_with_hailou(
            llm_prompt, scene_data, 0, "test_llm"
        )

        if result:
            print(f"✅ LLM prompt test successful: {result}")
            return True
        else:
            print("❌ LLM prompt test failed")
            return False

    except Exception as e:
        print(f"❌ Single prompt test error: {e}")
        return False

if __name__ == "__main__":
    print("🚀 Starting LLM Prompt Generation Tests")
    print("=" * 60)

    # Test 1: Single LLM prompt
    success1 = test_single_llm_prompt()

    # Test 2: Full scene generation with LLM prompts
    success2 = test_llm_prompt_generation()

    print("\n" + "=" * 60)
    print("📊 Test Results:")
    print(f"   Single LLM Prompt: {'✅ PASSED' if success1 else '❌ FAILED'}")
    print(f"   Full Scene Generation: {'✅ PASSED' if success2 else '❌ FAILED'}")

    if success1 and success2:
        print("\n🎉 All LLM prompt tests passed! Scene images should now be generated properly.")
    else:
        print("\n⚠️ Some tests failed. Check the output above for details.")
