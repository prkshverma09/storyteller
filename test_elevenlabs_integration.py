"""
Test script for ElevenLabs SSML integration

This script tests the complete pipeline with emotion analysis and SSML generation.
"""

from src.storyteller.example import build_audio_drama

# Test with a simple story
test_story = """
Sally was walking through the forest when she heard a strange noise behind her.
She turned around quickly, but there was nothing there. "Hello?" she called out nervously.
A voice replied from somewhere in the trees: "Don't be afraid, Sally. I've been waiting for you."
Sally's heart raced as she realized she wasn't alone in the forest.
"""

print("🎭 Testing ElevenLabs SSML Integration")
print("=" * 60)
print(f"Test Story:\n{test_story}\n")
print("=" * 60)

# Run the audio drama generation
success = build_audio_drama(story_text=test_story)

if success:
    print("\n✅ Test completed successfully!")
    print("📁 Check 'final_drama.wav' for the generated audio")
    print("📁 Check 'audio_segments/' for individual audio segments")
else:
    print("\n❌ Test failed. Please check the error messages above.")

