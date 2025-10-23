import os
import re
import wave
import json
from typing import List, Dict, Any
from deepgram import DeepgramClient
import google.generativeai as genai
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# --- CONFIGURATION ---

# 1. Set your API Keys from environment variables
DEEPGRAM_API_KEY = os.getenv("DEEPGRAM_API_KEY")
if not DEEPGRAM_API_KEY:
    raise ValueError("DEEPGRAM_API_KEY environment variable is required. Please set it in your .env file.")

GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
if not GOOGLE_API_KEY:
    raise ValueError("GOOGLE_API_KEY environment variable is required. Please set it in your .env file.")

# 2. Define Your Character-to-Voice Map
# Using more commonly available voice models
VOICE_MAP = {
    "NARRATOR": "aura-asteria-en",
    "JAMES": "aura-luna-en",  # Using luna for James
    "SALLY": "aura-luna-en",  # Using luna for Sally
    "MARK": "aura-asteria-en",  # Using asteria for Mark
    "MARK'S DAD": "aura-asteria-en",  # Using asteria for Mark's Dad
    "SALLY'S MOM": "aura-luna-en",  # Using luna for Sally's Mom
    "POLICE CAPTAIN": "aura-asteria-en"  # Using asteria for Police Captain
}

# 3. Your Drama Script (abbreviated for this example)
DRAMA_SCRIPT = [
    {"character": "NARRATOR", "line": "A simple game of hide-and-seek leads the children into the adventure of their lives."},
    {"character": "MARK", "line": "(Sad voice) I guess I’ll just go home."},
    {"character": "JAMES", "line": "Aww come on. We still have time for another game of – of something."},
    {"character": "SALLY", "line": "I have an idea! Let’s play Hide-and-Seek."},
    {"character": "JAMES", "line": "I was just going to say that!"},
    {"character": "SALLY", "line": "(Snapping) Yah, I’ll bet. You always say you were thinking of whatever I think of."},
    # --- Add the rest of your script here ---
]

# 4. Define output directory and final file
OUTPUT_DIR = "audio_segments"
FINAL_FILE = "final_drama.wav"

# --- HELPER FUNCTION ---

def clean_text(text):
    """
    Removes emotional cues and sound effect descriptions
    (like (Sad voice), (Yelling), etc.) so the TTS doesn't try to read them.
    """
    return re.sub(r'\([^)]*\)', '', text).strip()


def combine_audio_files(input_files, output_file):
    """
    Combine multiple WAV files into a single WAV file.

    Args:
        input_files (list): List of input WAV file paths
        output_file (str): Output WAV file path
    """
    if not input_files:
        print("No audio files to combine.")
        return False

    try:
        # Read the first file to get the parameters
        with wave.open(input_files[0], 'rb') as first_file:
            params = first_file.getparams()

        # Create output file with same parameters
        with wave.open(output_file, 'wb') as output:
            output.setparams(params)

            # Write all input files to output
            for input_file in input_files:
                if os.path.exists(input_file):
                    with wave.open(input_file, 'rb') as input_wav:
                        # Read and write frames
                        frames = input_wav.readframes(input_wav.getnframes())
                        output.writeframes(frames)
                        print(f"✅ Added {input_file} to combined audio")
                else:
                    print(f"⚠️  File not found: {input_file}")

        print(f"🎉 Successfully combined {len(input_files)} audio files into {output_file}")
        return True

    except Exception as e:
        print(f"❌ Error combining audio files: {e}")
        return False

def convert_story_to_drama_script(story_text: str) -> List[Dict[str, str]]:
    """
    Convert a random story text into a drama script format using Google Gemini.

    Args:
        story_text (str): The input story text to convert

    Returns:
        List[Dict[str, str]]: A list of dictionaries with 'character' and 'line' keys,
                             similar to the DRAMA_SCRIPT format
    """
    try:
        # Configure Google Generative AI
        genai.configure(api_key=GOOGLE_API_KEY)

        # Initialize the Gemini model
        model = genai.GenerativeModel('gemini-2.0-flash-001')

        # Create a detailed prompt for the LLM
        prompt = f"""
You are a professional scriptwriter specializing in converting stories into dramatic scripts for audio production.

Convert the following story text into a drama script format. The script should:

1. Break the story into dialogue and narration
2. Assign characters appropriate names (avoid generic names like "Person A")
3. Include a NARRATOR for descriptive passages
4. Add emotional cues in parentheses when appropriate (e.g., "(excited)", "(worried)", "(whispering)")
5. Keep dialogue natural and engaging
6. Ensure the script flows well for audio production

Story to convert:
{story_text}

Return ONLY a valid JSON array where each object has:
- "character": the character name (string)
- "line": the dialogue or narration (string)

Example format:
[
    {{"character": "NARRATOR", "line": "Once upon a time, in a small village..."}},
    {{"character": "ALICE", "line": "(excited) I can't believe we're finally here!"}},
    {{"character": "BOB", "line": "Me neither. This place is amazing."}}
]

Make sure the JSON is valid and properly formatted.
"""

        # Call Gemini API
        response = model.generate_content(
            prompt,
            generation_config=genai.types.GenerationConfig(
                temperature=0.7,
                max_output_tokens=2000,
            )
        )

        # Extract the response content
        response_text = response.text.strip()

        # Try to parse the JSON response
        try:
            # Remove any markdown formatting if present
            if response_text.startswith("```json"):
                response_text = response_text[7:]
            if response_text.endswith("```"):
                response_text = response_text[:-3]

            drama_script = json.loads(response_text)

            # Validate the format
            if not isinstance(drama_script, list):
                raise ValueError("Response is not a list")

            for item in drama_script:
                if not isinstance(item, dict) or "character" not in item or "line" not in item:
                    raise ValueError("Invalid item format in response")

            print(f"✅ Successfully converted story to drama script with {len(drama_script)} lines")
            return drama_script

        except json.JSONDecodeError as e:
            print(f"❌ Failed to parse JSON response: {e}")
            print(f"Raw response: {response_text}")
            return []
        except ValueError as e:
            print(f"❌ Invalid response format: {e}")
            print(f"Raw response: {response_text}")
            return []

    except Exception as e:
        print(f"❌ Error converting story to drama script: {e}")
        return []

# --- MAIN ORCHESTRATION LOGIC ---

def build_audio_drama():
    try:
        # Initialize the Deepgram Client with API key
        deepgram = DeepgramClient(api_key=DEEPGRAM_API_KEY)

        # Create a directory to store individual audio segments
        if not os.path.exists(OUTPUT_DIR):
            os.makedirs(OUTPUT_DIR)

        print("Starting audio generation, line by line...")
        segment_files = [] # To store the paths of generated files

        # --- STEP 1: Generate Audio (Line by Line) ---
        for i, entry in enumerate(DRAMA_SCRIPT):
            character = entry["character"]
            line = entry["line"]

            # Get the voice for this character
            voice_model = VOICE_MAP.get(character)
            if not voice_model:
                print(f"Warning: No voice found for character '{character}'. Using default.")
                voice_model = "aura-asteria-en" # Default to narrator

            # Clean the text (remove "(Sad voice)")
            text_to_speak = clean_text(line)

            # Skip empty lines (e.g., if a line was *only* an action)
            if not text_to_speak:
                continue

            print(f"Generating line {i}: {character} ({voice_model})...")

            # Define the output filename for this segment
            filename = os.path.join(OUTPUT_DIR, f"line_{i:04d}.wav")
            segment_files.append(filename)

            try:
                # Call the Deepgram API
                # The 'generate' method returns an iterator of bytes
                audio_iterator = deepgram.speak.v1.audio.generate(
                    text=text_to_speak,
                    model=voice_model,
                    encoding="linear16",
                    container="wav"
                )

                # Write the audio data to file
                with open(filename, 'wb') as audio_file:
                    for chunk in audio_iterator:
                        audio_file.write(chunk)

                print(f"✅ Successfully generated: {filename}")

            except Exception as e:
                print(f"❌ Failed to generate audio for line {i} ({character}): {e}")
                # Remove the filename from segment_files if generation failed
                if filename in segment_files:
                    segment_files.remove(filename)
                continue

        print("All audio segments generated.")
        print(f"Individual audio files saved in '{OUTPUT_DIR}' directory.")

        # --- STEP 2: Combine the Audio Programmatically ---
        if segment_files:
            print("\n🎵 Combining audio files programmatically...")
            success = combine_audio_files(segment_files, FINAL_FILE)
            if success:
                print(f"🎭 Final audio drama saved to '{FINAL_FILE}'")
            else:
                print("❌ Failed to combine audio files")
                print("You can manually combine them using ffmpeg:")
                print(f"ffmpeg -i \"concat:{'|'.join(segment_files)}\" -acodec copy {FINAL_FILE}")
        else:
            print("❌ No audio files were generated successfully")

    except Exception as e:
        print(f"An error occurred: {e}")

def demo_story_conversion():
    """
    Demonstration function showing how to convert a story to drama script format.
    """
    # Example story text
    sample_story = """
    Sarah was walking through the forest when she heard a strange noise behind her.
    She turned around quickly, but there was nothing there. The wind rustled the leaves
    above her head. "Hello?" she called out nervously. A voice replied from somewhere
    in the trees: "Don't be afraid, Sarah. I've been waiting for you." Sarah's heart
    raced as she realized she wasn't alone in the forest.
    """

    print("🎭 Converting story to drama script...")
    print(f"Original story:\n{sample_story.strip()}\n")

    # Convert the story to drama script format
    drama_script = convert_story_to_drama_script(sample_story)

    if drama_script:
        print("📝 Generated Drama Script:")
        print("-" * 50)
        for i, entry in enumerate(drama_script, 1):
            character = entry["character"]
            line = entry["line"]
            print(f"{i:2d}. {character}: {line}")
        print("-" * 50)

        # You can now use this drama_script with the build_audio_drama function
        # by replacing DRAMA_SCRIPT with the generated script
        return drama_script
    else:
        print("❌ Failed to convert story to drama script")
        return []

# --- RUN THE ORCHESTRATOR ---
if __name__ == "__main__":
    # Uncomment the line below to test story conversion
    # demo_story_conversion()

    # Run the original audio drama generation
    build_audio_drama()
