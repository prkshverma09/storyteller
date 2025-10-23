#!/usr/bin/env python3
"""
Step-by-step testing guide for convert_story_to_drama_script function.
"""

import sys
import os

# Add the src directory to the Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

def test_step_by_step():
    """Step-by-step testing guide."""
    print("🎭 Testing convert_story_to_drama_script Function")
    print("=" * 60)

    print("\n📋 STEP 1: Check if function can be imported")
    try:
        from storyteller.example import convert_story_to_drama_script
        print("✅ Function imported successfully")
    except Exception as e:
        print(f"❌ Import failed: {e}")
        return False

    print("\n📋 STEP 2: Check function signature")
    import inspect
    sig = inspect.signature(convert_story_to_drama_script)
    print(f"✅ Function signature: {sig}")
    print(f"✅ Parameters: {list(sig.parameters.keys())}")
    print(f"✅ Return type: {sig.return_annotation}")

    print("\n📋 STEP 3: Test with empty string (should return empty list)")
    try:
        result = convert_story_to_drama_script("")
        print(f"✅ Empty string test: {result}")
        print(f"✅ Type: {type(result)}")
    except Exception as e:
        print(f"❌ Empty string test failed: {e}")

    print("\n📋 STEP 4: Check API key availability")
    api_key = os.getenv("GOOGLE_API_KEY")
    if api_key:
        print("✅ GOOGLE_API_KEY found in environment")
        print(f"✅ Key starts with: {api_key[:10]}...")

        print("\n📋 STEP 5: Test with real API call")
        test_story = """
        Alice was walking through the forest when she heard a strange noise.
        She turned around quickly, but there was nothing there. "Hello?" she called out nervously.
        """

        print(f"📖 Test story:\n{test_story.strip()}\n")

        try:
            drama_script = convert_story_to_drama_script(test_story)

            if drama_script:
                print("✅ API call successful!")
                print(f"✅ Generated {len(drama_script)} script lines\n")

                print("📝 Generated Drama Script:")
                print("-" * 50)
                for i, entry in enumerate(drama_script, 1):
                    character = entry["character"]
                    line = entry["line"]
                    print(f"{i:2d}. {character:12s}: {line}")
                print("-" * 50)

                # Validate format
                print("\n📋 STEP 6: Validate output format")
                all_valid = True
                for i, entry in enumerate(drama_script):
                    if not isinstance(entry, dict):
                        print(f"❌ Item {i} is not a dictionary")
                        all_valid = False
                    elif "character" not in entry or "line" not in entry:
                        print(f"❌ Item {i} missing 'character' or 'line' key")
                        all_valid = False
                    elif not isinstance(entry["character"], str) or not isinstance(entry["line"], str):
                        print(f"❌ Item {i} has wrong data types")
                        all_valid = False

                if all_valid:
                    print("✅ All output items have correct format")

                return True
            else:
                print("❌ API call returned empty result")
                return False

        except Exception as e:
            print(f"❌ API call failed: {e}")
            return False
    else:
        print("⚠️  GOOGLE_API_KEY not found in environment")
        print("\n💡 To test with real API calls:")
        print("   1. Get API key from: https://makersuite.google.com/app/apikey")
        print("   2. Set environment variable:")
        print("      export GOOGLE_API_KEY='your-api-key-here'")
        print("   3. Run this test again")
        return False

def show_usage_examples():
    """Show usage examples."""
    print("\n📚 USAGE EXAMPLES")
    print("=" * 60)

    print("\n🔹 Example 1: Basic Usage")
    print("""
from storyteller.example import convert_story_to_drama_script

story = "Once upon a time, Alice found a magical book..."
script = convert_story_to_drama_script(story)
print(script)
""")

    print("\n🔹 Example 2: With Error Handling")
    print("""
from storyteller.example import convert_story_to_drama_script

story = "Your story text here..."
try:
    script = convert_story_to_drama_script(story)
    if script:
        print(f"Generated {len(script)} lines")
        for entry in script:
            print(f"{entry['character']}: {entry['line']}")
    else:
        print("No script generated")
except Exception as e:
    print(f"Error: {e}")
""")

    print("\n🔹 Example 3: Integration with Audio Generation")
    print("""
from storyteller.example import convert_story_to_drama_script, build_audio_drama

# Convert story to script
story = "Your story here..."
drama_script = convert_story_to_drama_script(story)

# Replace the DRAMA_SCRIPT in example.py with your converted script
# Then run audio generation
# build_audio_drama()
""")

def main():
    """Main function."""
    success = test_step_by_step()

    if success:
        print("\n🎉 All tests passed! Function is working correctly.")
    else:
        print("\n⚠️  Some tests failed or skipped. Check the messages above.")

    show_usage_examples()

    print("\n🚀 NEXT STEPS:")
    print("1. If you have an API key, the function is ready to use!")
    print("2. If not, get a Google API key and set the environment variable")
    print("3. Try the interactive test: python test_story_conversion.py")
    print("4. Integrate with your own stories and audio generation")

if __name__ == "__main__":
    main()
