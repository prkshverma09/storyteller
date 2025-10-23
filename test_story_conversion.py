#!/usr/bin/env python3
"""
Test script for the story-to-drama conversion functionality.
This script demonstrates how to use the convert_story_to_drama_script function.
"""

import sys
import os

# Add the src directory to the Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from storyteller.example import convert_story_to_drama_script

def test_story_conversion():
    """Test the story conversion function with a sample story."""

    # Sample story for testing
    test_story = """
    Emma was a young librarian who loved books more than anything. One evening,
    while closing up the library, she heard pages rustling from the fiction section.
    "That's strange," she thought. "I'm sure I'm the only one here." She walked
    toward the sound and found an old book glowing softly on the shelf. As she
    reached out to touch it, the book opened by itself, and a voice whispered,
    "Emma, you've been chosen to protect the stories of the world."
    """

    print("🧪 Testing Story-to-Drama Conversion")
    print("=" * 60)
    print(f"Original Story:\n{test_story.strip()}\n")

    try:
        # Convert the story to drama script
        drama_script = convert_story_to_drama_script(test_story)

        if drama_script:
            print("✅ Conversion Successful!")
            print(f"Generated {len(drama_script)} script lines\n")

            print("📝 Generated Drama Script:")
            print("-" * 60)
            for i, entry in enumerate(drama_script, 1):
                character = entry["character"]
                line = entry["line"]
                print(f"{i:2d}. {character:12s}: {line}")
            print("-" * 60)

            # Show character analysis
            characters = set(entry["character"] for entry in drama_script)
            print(f"\n🎭 Characters in the script: {', '.join(sorted(characters))}")

            return True
        else:
            print("❌ Conversion failed - no script generated")
            return False

    except Exception as e:
        print(f"❌ Error during conversion: {e}")
        return False

def interactive_test():
    """Allow user to input their own story for conversion."""
    print("\n🎯 Interactive Story Conversion Test")
    print("=" * 60)
    print("Enter your own story text (press Ctrl+D or Ctrl+Z when done):")
    print()

    try:
        # Read multi-line input
        lines = []
        while True:
            try:
                line = input()
                lines.append(line)
            except EOFError:
                break

        user_story = '\n'.join(lines).strip()

        if not user_story:
            print("No story provided. Exiting.")
            return False

        print(f"\n📖 Your Story:\n{user_story}\n")

        # Convert the user's story
        drama_script = convert_story_to_drama_script(user_story)

        if drama_script:
            print("✅ Your story has been converted to a drama script!")
            print(f"Generated {len(drama_script)} script lines\n")

            print("📝 Your Drama Script:")
            print("-" * 60)
            for i, entry in enumerate(drama_script, 1):
                character = entry["character"]
                line = entry["line"]
                print(f"{i:2d}. {character:12s}: {line}")
            print("-" * 60)

            return True
        else:
            print("❌ Failed to convert your story")
            return False

    except KeyboardInterrupt:
        print("\n\nTest cancelled by user.")
        return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

if __name__ == "__main__":
    print("🎭 StoryTeller - Story to Drama Script Converter")
    print("=" * 60)

    # Check if Google API key is available
    if not os.getenv("GOOGLE_API_KEY"):
        print("❌ Error: GOOGLE_API_KEY environment variable not set.")
        print("Please set your Google API key in a .env file or environment variable.")
        print("Example: export GOOGLE_API_KEY='your-api-key-here'")
        print("Get your API key from: https://makersuite.google.com/app/apikey")
        sys.exit(1)

    # Run the test
    success = test_story_conversion()

    if success:
        print("\n🎉 Test completed successfully!")

        # Ask if user wants to try their own story
        try:
            response = input("\nWould you like to test with your own story? (y/n): ").lower().strip()
            if response in ['y', 'yes']:
                interactive_test()
        except KeyboardInterrupt:
            print("\nGoodbye!")
    else:
        print("\n❌ Test failed. Please check your API key and internet connection.")
        sys.exit(1)
