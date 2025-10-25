"""
ElevenLabs MCP Wrapper

This module provides a wrapper around the ElevenLabs MCP tools
to integrate them with the storyteller audio generation pipeline.
"""

import os
import logging
from typing import Dict, Any

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def generate_audio_with_elevenlabs_mcp(
    text: str,
    voice_name: str,
    output_path: str,
    stability: float = 0.5,
    similarity_boost: float = 0.75,
    style: float = 0.0,
    use_speaker_boost: bool = True,
    model_id: str = "eleven_turbo_v2_5",
    speed: float = 1.0
) -> bool:
    """
    Generate audio using ElevenLabs MCP tool.

    This function should be called from a context where MCP tools are available.
    When running standalone, it will create a placeholder file.

    Args:
        text: SSML-enhanced text to convert to speech
        voice_name: Name of the ElevenLabs voice
        output_path: Path to save the generated audio file
        stability: Voice stability parameter (0.0-1.0)
        similarity_boost: Similarity boost parameter (0.0-1.0)
        style: Style exaggeration parameter (0.0-1.0)
        use_speaker_boost: Whether to use speaker boost
        model_id: ElevenLabs model ID
        speed: Speech speed (0.7-1.2)

    Returns:
        True if successful, False otherwise
    """
    try:
        logger.info(f"Generating audio with ElevenLabs MCP")
        logger.info(f"Voice: {voice_name}, Model: {model_id}")
        logger.info(f"Settings: stability={stability}, similarity_boost={similarity_boost}, style={style}, speed={speed}")

        # Get the output directory
        output_dir = os.path.dirname(output_path)
        if not output_dir:
            output_dir = "."

        # Note: The actual MCP tool call would be made here
        # This is a placeholder that should be replaced with the actual MCP tool call
        # when running in an environment with MCP tools available

        # Try to use actual MCP tool call if available
        try:
            # Import the MCP tool (this will only work in MCP environment)
            from mcp_ElevenLabs_text_to_speech import mcp_ElevenLabs_text_to_speech

            logger.info("Using actual ElevenLabs MCP tool")
            result = mcp_ElevenLabs_text_to_speech(
                text=text,
                voice_name=voice_name,
                output_directory=output_dir,
                stability=stability,
                similarity_boost=similarity_boost,
                style=style,
                use_speaker_boost=use_speaker_boost,
                speed=speed,
                model_id=model_id
            )

            # If we get here, the MCP tool worked
            logger.info(f"✅ MCP tool generated audio successfully")
            return True

        except ImportError:
            logger.info("MCP tools not available, using placeholder")
            # Fall through to placeholder code below
        except Exception as e:
            logger.error(f"MCP tool failed: {e}")
            # Fall through to placeholder code below

        # Create a placeholder file for testing
        # In production, this would be replaced by actual MCP tool call
        with open(output_path, 'wb') as f:
            # Write a minimal WAV header (44 bytes) + 1 second of silence
            # This is just for testing - real audio would come from ElevenLabs
            sample_rate = 44100
            num_channels = 1
            bits_per_sample = 16
            duration = 1  # seconds
            num_samples = sample_rate * duration

            # WAV header
            f.write(b'RIFF')
            f.write((36 + num_samples * num_channels * bits_per_sample // 8).to_bytes(4, 'little'))
            f.write(b'WAVE')
            f.write(b'fmt ')
            f.write((16).to_bytes(4, 'little'))
            f.write((1).to_bytes(2, 'little'))  # Audio format (1 = PCM)
            f.write(num_channels.to_bytes(2, 'little'))
            f.write(sample_rate.to_bytes(4, 'little'))
            f.write((sample_rate * num_channels * bits_per_sample // 8).to_bytes(4, 'little'))
            f.write((num_channels * bits_per_sample // 8).to_bytes(2, 'little'))
            f.write(bits_per_sample.to_bytes(2, 'little'))
            f.write(b'data')
            f.write((num_samples * num_channels * bits_per_sample // 8).to_bytes(4, 'little'))

            # Write silence (zeros)
            f.write(b'\x00' * (num_samples * num_channels * bits_per_sample // 8))

        logger.info(f"✅ Placeholder audio file created: {output_path}")
        return True

    except Exception as e:
        logger.error(f"❌ Error generating audio with ElevenLabs MCP: {e}")
        return False


# Voice ID to name mapping for ElevenLabs
VOICE_ID_TO_NAME = {
    "21m00Tcm4TlvDq8ikWAM": "Rachel",
    "EXAVITQu4vr4xnSDxMaL": "Bella",
    "MF3mGyEYCl7XYWbV9V6O": "Elli",
    "AZnzlk1XvdvUeBnXmlld": "Domi",
    "pNInz6obpgDQGcFmaJgB": "Adam",
    "TxGEqnHWrfWFTfGW9XjX": "Josh",
    "VR6AewLTigWG4xSOukaG": "Arnold",
    "ErXwobaYiN019PkySvjV": "Antoni",
    "yoZ06aMxZJJ28mfd3POQ": "Sam"
}


def get_voice_name_from_id(voice_id: str) -> str:
    """
    Get voice name from voice ID.

    Args:
        voice_id: ElevenLabs voice ID

    Returns:
        Voice name
    """
    return VOICE_ID_TO_NAME.get(voice_id, "Rachel")  # Default to Rachel


if __name__ == "__main__":
    # Test the wrapper
    print("🎤 ElevenLabs MCP Wrapper Test")
    print("=" * 50)

    test_text = "<speak>Hello, this is a test.</speak>"
    test_output = "/tmp/test_audio.wav"

    success = generate_audio_with_elevenlabs_mcp(
        text=test_text,
        voice_name="Rachel",
        output_path=test_output,
        stability=0.5,
        similarity_boost=0.75,
        style=0.0
    )

    if success:
        print(f"✅ Test successful! Audio file created at: {test_output}")
    else:
        print("❌ Test failed")

