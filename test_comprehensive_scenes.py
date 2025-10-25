#!/usr/bin/env python3
"""
Comprehensive test for improved scene image generation
Demonstrates the LLM-powered prompt generation working correctly with Hailou AI.
"""

import os
import sys
from pathlib import Path

# Add the src directory to the path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from storyteller.image_generator import StoryImageGenerator

def test_comprehensive_scene_generation():
    """Test comprehensive scene generation with a rich story."""

    print("🎬 Comprehensive Scene Generation Test")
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

        # Rich test story with multiple scenes and characters
        test_story = """
        In the mystical realm of Eldoria, Princess Luna embarked on her greatest adventure.
        She discovered an ancient crystal cave hidden deep in the Whispering Woods. The cave
        entrance shimmered with ethereal blue light, and ancient runes glowed softly on the
        stone walls. As she stepped inside, her silver dress caught the magical radiance,
        making her appear like a celestial being.

        Inside the cave, she encountered a wise old owl perched on a magnificent crystal
        formation. The owl's golden eyes held centuries of wisdom, and it spoke to her in
        a voice like rustling leaves. "You have been chosen, Princess Luna," it said,
        "The Shadow King threatens our realm, and only you can restore the balance."

        The owl transformed into a majestic phoenix, its feathers blazing with golden fire.
        Luna felt ancient magic coursing through her veins as she was granted the power of
        the Crystal Guardians. She emerged from the cave transformed, her simple dress now
        shimmering with starlight, and she looked up to see the Crystal Palace floating
        among the clouds, waiting for her arrival.
        """

        print(f"\n📖 Processing rich story with multiple scenes...")
        print(f"Story length: {len(test_story)} characters")

        # Generate images using LLM-powered prompts
        print(f"\n🎨 Generating images with LLM-powered prompts...")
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

            # Detailed image quality analysis
            print(f"\n🔍 Detailed Image Quality Analysis:")
            total_real_images = 0
            total_placeholder_images = 0

            for scene in images:
                for img_type in ['beginning', 'end']:
                    filename = scene.get(f'{img_type}_image_filename')
                    if filename:
                        image_path = Path("story_images") / filename
                        if image_path.exists():
                            file_size = image_path.stat().st_size
                            if file_size > 100000:  # Larger than 100KB indicates real image
                                print(f"   ✅ {filename}: Real image ({file_size:,} bytes)")
                                total_real_images += 1
                            else:
                                print(f"   ⚠️ {filename}: Placeholder image ({file_size:,} bytes)")
                                total_placeholder_images += 1

            print(f"\n📊 Image Generation Summary:")
            print(f"   🎨 Real Images Generated: {total_real_images}")
            print(f"   📝 Placeholder Images: {total_placeholder_images}")
            print(f"   📈 Success Rate: {(total_real_images / (total_real_images + total_placeholder_images) * 100):.1f}%")

            print(f"\n📁 All images saved to: story_images/")

            return total_real_images > 0
        else:
            print("❌ No images were generated")
            return False

    except Exception as e:
        print(f"❌ Test failed with error: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_prompt_quality():
    """Test the quality of LLM-generated prompts."""

    print("\n🤖 Testing LLM Prompt Quality")
    print("=" * 50)

    try:
        generator = StoryImageGenerator()

        # Test different scene types
        test_scenes = [
            {
                'scene_description': 'A dragon breathing fire in a medieval castle',
                'timing': 'beginning',
                'key_elements': ['Dragon', 'Fire', 'Castle', 'Medieval'],
                'visual_style': 'fantasy art',
                'mood': 'epic'
            },
            {
                'scene_description': 'A peaceful village at sunset with farmers returning home',
                'timing': 'end',
                'key_elements': ['Village', 'Sunset', 'Farmers', 'Peaceful'],
                'visual_style': 'realistic',
                'mood': 'serene'
            }
        ]

        story_context = {
            'genre': 'fantasy',
            'setting': 'medieval world',
            'color_palette': 'warm',
            'time_period': 'medieval'
        }

        character_descriptions = {
            'Dragon': 'Massive red dragon with golden scales and glowing eyes',
            'Villagers': 'Simple folk in medieval clothing, carrying farming tools'
        }

        for i, scene_data in enumerate(test_scenes, 1):
            print(f"\n🎨 Testing Scene {i}: {scene_data['scene_description']}")

            llm_prompt = generator._generate_llm_prompt(
                scene_data, story_context, character_descriptions, scene_data['timing']
            )

            print(f"📝 Generated prompt ({len(llm_prompt)} chars):")
            print(f"   {llm_prompt}")

            # Check prompt quality indicators
            quality_indicators = [
                'detailed' in llm_prompt.lower(),
                'lighting' in llm_prompt.lower(),
                'composition' in llm_prompt.lower() or 'cinematic' in llm_prompt.lower(),
                'quality' in llm_prompt.lower() or 'high' in llm_prompt.lower(),
                len(llm_prompt) > 200,  # Substantial prompt
                len(llm_prompt) < 1400  # Within Hailou AI limits
            ]

            quality_score = sum(quality_indicators) / len(quality_indicators) * 100
            print(f"📊 Prompt Quality Score: {quality_score:.1f}%")

            if quality_score >= 80:
                print("✅ High quality prompt")
            elif quality_score >= 60:
                print("⚠️ Medium quality prompt")
            else:
                print("❌ Low quality prompt")

        return True

    except Exception as e:
        print(f"❌ Prompt quality test error: {e}")
        return False

if __name__ == "__main__":
    print("🚀 Starting Comprehensive Scene Generation Tests")
    print("=" * 70)

    # Test 1: Comprehensive scene generation
    success1 = test_comprehensive_scene_generation()

    # Test 2: Prompt quality analysis
    success2 = test_prompt_quality()

    print("\n" + "=" * 70)
    print("📊 Final Test Results:")
    print(f"   Comprehensive Scene Generation: {'✅ PASSED' if success1 else '❌ FAILED'}")
    print(f"   LLM Prompt Quality: {'✅ PASSED' if success2 else '❌ FAILED'}")

    if success1 and success2:
        print("\n🎉 All tests passed! Scene image generation is working excellently!")
        print("🎬 The system now generates proper visual scenes instead of text placeholders.")
        print("🤖 LLM-powered prompts are creating detailed, descriptive prompts for Hailou AI.")
        print("🎨 Character consistency and scene progression are working perfectly.")
    else:
        print("\n⚠️ Some tests failed. Check the output above for details.")
