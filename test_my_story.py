#!/usr/bin/env python3
"""
Simple Story to Drama Audio Test
Use this script to test the complete pipeline with your own stories.
"""

import os
import sys
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from storyteller.example import build_audio_drama

def main():
    """Main function to test story to drama audio generation."""

    print("🎭 Story to Drama Audio Generator")
    print("=" * 50)

    # You can modify this story or add your own
    story = """
    The old lighthouse keeper was alone on the island when the storm hit.
    "This is the worst storm I've seen in years," he muttered to himself.
    Suddenly, he heard a knock at the door. "Who could be out there in this weather?"
    He opened the door to find a young woman, soaked and shivering.
    "Please, can you help me?" she asked desperately.
    "Of course, come in quickly!" he replied with concern.
    As they sat by the fire, she told him her incredible story of survival.
    """

    print("📖 Your Story:")
    print("-" * 40)
    print(story.strip())
    print("-" * 40)

    print(f"\n🎭 Starting audio generation...")
    print(f"📝 Story length: {len(story)} characters")

    # Generate the audio drama
    success = build_audio_drama(story_text=story)

    if success:
        print(f"\n🎉 Audio drama generated successfully!")
        print(f"📁 Final drama: final_drama.wav")
        print(f"📁 Individual segments: audio_segments/")

        # Show file info
        if os.path.exists('final_drama.wav'):
            size = os.path.getsize('final_drama.wav')
            print(f"📊 File size: {size:,} bytes ({size/1024/1024:.1f} MB)")

        print(f"\n🎧 You can now play 'final_drama.wav' to hear your story!")

    else:
        print(f"\n❌ Audio generation failed!")

    return success

if __name__ == "__main__":
    try:
        success = main()
        if success:
            print(f"\n✅ Test completed successfully!")
        else:
            print(f"\n❌ Test failed!")
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
