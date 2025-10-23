#!/usr/bin/env python3
"""
Audio File Combiner Utility

This script combines multiple WAV audio files into a single WAV file.
It can be used independently or as part of the StoryTeller project.
"""

import os
import sys
import wave
from pathlib import Path


def combine_audio_files(input_files, output_file):
    """
    Combine multiple WAV files into a single WAV file.

    Args:
        input_files (list): List of input WAV file paths
        output_file (str): Output WAV file path

    Returns:
        bool: True if successful, False otherwise
    """
    if not input_files:
        print("❌ No audio files to combine.")
        return False

    # Filter out non-existent files
    existing_files = [f for f in input_files if os.path.exists(f)]
    if not existing_files:
        print("❌ None of the specified files exist.")
        return False

    if len(existing_files) != len(input_files):
        missing_files = set(input_files) - set(existing_files)
        print(f"⚠️  Warning: {len(missing_files)} files not found: {missing_files}")

    try:
        # Read the first file to get the parameters
        with wave.open(existing_files[0], 'rb') as first_file:
            params = first_file.getparams()

        print(f"📊 Audio parameters: {params.nchannels} channels, {params.sampwidth} bytes/sample, {params.framerate} Hz")

        # Create output file with same parameters
        with wave.open(output_file, 'wb') as output:
            output.setparams(params)

            total_frames = 0
            # Write all input files to output
            for i, input_file in enumerate(existing_files):
                with wave.open(input_file, 'rb') as input_wav:
                    # Verify parameters match
                    if input_wav.getparams() != params:
                        print(f"⚠️  Warning: {input_file} has different audio parameters")

                    # Read and write frames
                    frames = input_wav.readframes(input_wav.getnframes())
                    output.writeframes(frames)
                    total_frames += input_wav.getnframes()
                    print(f"✅ Added {input_file} ({input_wav.getnframes()} frames)")

        # Calculate duration
        duration_seconds = total_frames / params.framerate
        print(f"🎉 Successfully combined {len(existing_files)} audio files into {output_file}")
        print(f"📏 Total duration: {duration_seconds:.2f} seconds ({total_frames} frames)")
        return True

    except Exception as e:
        print(f"❌ Error combining audio files: {e}")
        return False


def main():
    """Main function for command-line usage."""
    if len(sys.argv) < 3:
        print("Usage: python combine_audio.py <output_file.wav> <input1.wav> [input2.wav] ...")
        print("Example: python combine_audio.py final_drama.wav audio_segments/*.wav")
        sys.exit(1)

    output_file = sys.argv[1]
    input_files = sys.argv[2:]

    print(f"🎵 Combining {len(input_files)} audio files into {output_file}")
    success = combine_audio_files(input_files, output_file)

    if success:
        print("✅ Audio combination completed successfully!")
    else:
        print("❌ Audio combination failed!")
        sys.exit(1)


if __name__ == "__main__":
    main()
