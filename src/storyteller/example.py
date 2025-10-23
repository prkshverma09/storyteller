import os
import re
import wave
from deepgram import DeepgramClient
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# --- CONFIGURATION ---

# 1. Set your Deepgram API Key from environment variable
DEEPGRAM_API_KEY = os.getenv("DEEPGRAM_API_KEY")
if not DEEPGRAM_API_KEY:
    raise ValueError("DEEPGRAM_API_KEY environment variable is required. Please set it in your .env file.")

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

# --- RUN THE ORCHESTRATOR ---
if __name__ == "__main__":
    build_audio_drama()
