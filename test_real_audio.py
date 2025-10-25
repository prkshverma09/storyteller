#!/usr/bin/env python3
"""
Test Real ElevenLabs Audio Generation
This test generates actual ElevenLabs audio instead of placeholders.
"""

import os
import sys
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from storyteller.example import build_audio_drama

def test_real_audio():
    """Test with real ElevenLabs audio generation."""

    print("🎤 Testing Real ElevenLabs Audio Generation")
    print("=" * 60)

    # Simple test story
    story = """
    Alice was walking through the garden when she heard a voice.
    "Hello there!" said the voice cheerfully.
    Alice turned around and saw her friend Bob smiling at her.
    "Bob! I'm so happy to see you!" she exclaimed with joy.
    "I've been looking for you everywhere," Bob replied warmly.
    """

    print("📖 Test Story:")
    print("-" * 40)
    print(story.strip())
    print("-" * 40)

    print(f"\n🎭 Starting real audio generation...")
    print(f"📝 Story length: {len(story)} characters")

    # Generate the audio drama
    success = build_audio_drama(story_text=story)

    if success:
        print(f"\n🎉 Real audio drama generated successfully!")
        print(f"📁 Final drama: final_drama.wav")
        print(f"📁 Individual segments: audio_segments/")

        # Show file info
        if os.path.exists('final_drama.wav'):
            size = os.path.getsize('final_drama.wav')
            print(f"📊 File size: {size:,} bytes ({size/1024/1024:.1f} MB)")

            # Check if it's a real audio file (not placeholder)
            if size > 100000:  # Real audio should be much larger than placeholder
                print(f"✅ This appears to be real audio (not placeholder)")
            else:
                print(f"⚠️  File size suggests this might still be placeholder audio")

        print(f"\n🎧 You can now play 'final_drama.wav' to hear your story!")

    else:
        print(f"\n❌ Audio generation failed!")

    return success

if __name__ == "__main__":
    try:
        success = test_real_audio()
        if success:
            print(f"\n✅ Real audio test completed successfully!")
        else:
            print(f"\n❌ Real audio test failed!")
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
