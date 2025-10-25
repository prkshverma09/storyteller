#!/usr/bin/env python3
"""
Complete Pipeline Test: Story → Drama Audio Generation
This test demonstrates the full workflow from story text to final audio drama.
"""

import os
import sys
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from storyteller.example import build_audio_drama

def test_complete_pipeline():
    """Test the complete pipeline from story to drama audio."""

    print("🎭 Complete Pipeline Test: Story → Drama Audio")
    print("=" * 60)

    # Test story
    test_story = """
    Sarah was walking through the dark forest when she heard a mysterious voice calling her name.
    "Sarah... Sarah..." the voice whispered from the shadows.
    She turned around quickly, her heart pounding. "Who's there?" she called out nervously.
    A figure emerged from behind a tree - it was her long-lost friend, Mark.
    "Mark! I thought you were gone forever!" Sarah exclaimed with joy.
    "I've been waiting for you here," Mark replied with a warm smile.
    Sarah ran to hug him, tears of happiness streaming down her face.
    """

    print("📖 Test Story:")
    print("-" * 40)
    print(test_story.strip())
    print("-" * 40)

    print(f"\n🎭 Starting complete pipeline...")
    print(f"📝 Story length: {len(test_story)} characters")

    # Run the complete pipeline
    success = build_audio_drama(story_text=test_story)

    if success:
        print(f"\n🎉 Complete pipeline test successful!")
        print(f"📁 Check 'final_drama.wav' for the complete audio drama")
        print(f"📁 Check 'audio_segments/' for individual character lines")

        # Show file sizes
        if os.path.exists('final_drama.wav'):
            size = os.path.getsize('final_drama.wav')
            print(f"📊 Final drama file size: {size:,} bytes ({size/1024/1024:.1f} MB)")

        if os.path.exists('audio_segments'):
            segments = [f for f in os.listdir('audio_segments') if f.endswith('.wav')]
            print(f"📊 Generated {len(segments)} audio segments")

    else:
        print(f"\n❌ Complete pipeline test failed!")

    return success

def test_with_custom_story():
    """Test with a custom story provided by the user."""

    print("\n🎭 Custom Story Test")
    print("=" * 30)

    # You can modify this story for testing
    custom_story = """
    Detective Johnson was investigating a strange case in the old mansion.
    "There's something not right here," he muttered to himself.
    Suddenly, the lights flickered and a cold wind blew through the room.
    "Who goes there?" he called out, drawing his flashlight.
    A shadow moved in the corner, and he heard a soft laugh.
    "You'll never solve this mystery," the voice taunted.
    Johnson's heart raced as he realized he wasn't alone in the mansion.
    """

    print("📖 Custom Story:")
    print("-" * 40)
    print(custom_story.strip())
    print("-" * 40)

    print(f"\n🎭 Starting custom story pipeline...")

    # Run the pipeline
    success = build_audio_drama(story_text=custom_story)

    if success:
        print(f"\n🎉 Custom story test successful!")
        print(f"📁 Check 'final_drama.wav' for the complete audio drama")
    else:
        print(f"\n❌ Custom story test failed!")

    return success

def show_pipeline_steps():
    """Show what happens in each step of the pipeline."""

    print("\n🔍 Pipeline Steps Breakdown")
    print("=" * 40)

    steps = [
        "1. 📖 Story Text Input",
        "2. 🎭 Convert Story to Drama Script (character dialogue + narration)",
        "3. 🔍 Analyze Characters (identify speakers, count lines)",
        "4. 🎤 Create Voice Mapping (assign voices to characters)",
        "5. 🎭 Analyze Emotions (detect emotion for each line)",
        "6. 🎵 Generate SSML Tags (add speech markup for emotions)",
        "7. 🎤 Generate Audio (ElevenLabs TTS with emotion-aware settings)",
        "8. 🎵 Combine Audio (merge all segments into final drama)",
        "9. 📁 Save Final Drama (complete audio file)"
    ]

    for step in steps:
        print(f"   {step}")

    print(f"\n💡 Each step includes:")
    print(f"   • Emotion analysis using Google Gemini")
    print(f"   • SSML generation for natural speech")
    print(f"   • Voice parameter adjustment based on emotions")
    print(f"   • Individual audio segment generation")
    print(f"   • Automatic audio combination")

if __name__ == "__main__":
    try:
        # Show pipeline steps
        show_pipeline_steps()

        # Test complete pipeline
        success1 = test_complete_pipeline()

        # Test with custom story
        success2 = test_with_custom_story()

        if success1 and success2:
            print(f"\n🎉 All pipeline tests completed successfully!")
            print(f"📁 Generated files:")
            print(f"   • final_drama.wav - Complete audio drama")
            print(f"   • audio_segments/ - Individual character lines")
            print(f"   • test_line_*.mp3 - Emotion test samples")
        else:
            print(f"\n❌ Some pipeline tests failed!")

    except Exception as e:
        print(f"❌ Error during pipeline test: {e}")
        import traceback
        traceback.print_exc()
