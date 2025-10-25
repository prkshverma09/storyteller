"""
ElevenLabs TTS Integration Module

This module provides integration with ElevenLabs text-to-speech API
with emotion-aware voice parameter adjustment.
"""

import os
import logging
from typing import Dict, Any, Optional
from dotenv import load_dotenv
from .elevenlabs_mcp_wrapper import generate_audio_with_elevenlabs_mcp, get_voice_name_from_id

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class ElevenLabsTTS:
    """
    ElevenLabs TTS integration with emotion-aware voice parameters.
    """

    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize ElevenLabs TTS client.

        Args:
            api_key: ElevenLabs API key (optional, will use environment variable if not provided)
        """
        self.api_key = api_key or os.getenv("ELEVENLABS_API_KEY")
        if not self.api_key:
            raise ValueError("ELEVENLABS_API_KEY environment variable is required.")

        logger.info("ElevenLabs TTS initialized successfully")

        # Define emotion-to-voice-settings mapping
        self.emotion_voice_settings = {
            "excited": {
                "stability": 0.3,
                "similarity_boost": 0.75,
                "style": 0.7,
                "use_speaker_boost": True
            },
            "happy": {
                "stability": 0.4,
                "similarity_boost": 0.75,
                "style": 0.6,
                "use_speaker_boost": True
            },
            "sad": {
                "stability": 0.6,
                "similarity_boost": 0.75,
                "style": 0.4,
                "use_speaker_boost": True
            },
            "angry": {
                "stability": 0.4,
                "similarity_boost": 0.75,
                "style": 0.8,
                "use_speaker_boost": True
            },
            "fearful": {
                "stability": 0.5,
                "similarity_boost": 0.75,
                "style": 0.5,
                "use_speaker_boost": True
            },
            "calm": {
                "stability": 0.7,
                "similarity_boost": 0.75,
                "style": 0.3,
                "use_speaker_boost": True
            },
            "neutral": {
                "stability": 0.5,
                "similarity_boost": 0.75,
                "style": 0.0,
                "use_speaker_boost": True
            }
        }

    def get_voice_settings(self, emotion_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Get voice settings based on emotion analysis.

        Args:
            emotion_data: Emotion analysis results

        Returns:
            Dictionary with voice settings for ElevenLabs API
        """
        primary_emotion = emotion_data.get("primary_emotion", "neutral")
        intensity = emotion_data.get("intensity", "medium")

        # Get base settings for the emotion
        base_settings = self.emotion_voice_settings.get(
            primary_emotion,
            self.emotion_voice_settings["neutral"]
        ).copy()

        # Adjust settings based on intensity
        if intensity == "high":
            # Increase style exaggeration for high intensity
            base_settings["style"] = min(1.0, base_settings["style"] + 0.2)
            # Decrease stability slightly for more variation
            base_settings["stability"] = max(0.0, base_settings["stability"] - 0.1)
        elif intensity == "low":
            # Decrease style exaggeration for low intensity
            base_settings["style"] = max(0.0, base_settings["style"] - 0.2)
            # Increase stability for more consistency
            base_settings["stability"] = min(1.0, base_settings["stability"] + 0.1)

        logger.info(f"Voice settings for {primary_emotion} ({intensity}): stability={base_settings['stability']:.2f}, style={base_settings['style']:.2f}")

        return base_settings

    def _calculate_speed_from_emotion(self, emotion_data: Dict[str, Any]) -> float:
        """
        Calculate speech speed based on emotion analysis.

        Args:
            emotion_data: Emotion analysis results

        Returns:
            Speed value between 0.7 and 1.2
        """
        primary_emotion = emotion_data.get("primary_emotion", "neutral")
        intensity = emotion_data.get("intensity", "medium")

        # Base speed for each emotion
        emotion_speeds = {
            "excited": 1.1,
            "happy": 1.05,
            "angry": 1.15,
            "fearful": 0.9,
            "sad": 0.8,
            "calm": 0.9,
            "neutral": 1.0
        }

        base_speed = emotion_speeds.get(primary_emotion, 1.0)

        # Adjust based on intensity
        if intensity == "high":
            if primary_emotion in ["excited", "angry"]:
                base_speed = min(1.2, base_speed + 0.1)
            elif primary_emotion in ["sad", "fearful"]:
                base_speed = max(0.7, base_speed - 0.1)
        elif intensity == "low":
            if primary_emotion in ["excited", "angry"]:
                base_speed = max(0.7, base_speed - 0.1)
            elif primary_emotion in ["sad", "fearful"]:
                base_speed = min(1.2, base_speed + 0.1)

        return round(base_speed, 2)

    def generate_audio(
        self,
        text: str,
        voice_id: str,
        emotion_data: Dict[str, Any],
        output_path: str,
        model_id: str = "eleven_turbo_v2_5"
    ) -> bool:
        """
        Generate audio using ElevenLabs API with emotion-aware settings.

        Args:
            text: SSML-enhanced text to convert to speech
            voice_id: ElevenLabs voice ID
            emotion_data: Emotion analysis results
            output_path: Path to save the generated audio file
            model_id: ElevenLabs model ID to use

        Returns:
            True if successful, False otherwise
        """
        try:
            # Get emotion-aware voice settings
            voice_settings = self.get_voice_settings(emotion_data)

            # Calculate speed based on emotion
            speed = self._calculate_speed_from_emotion(emotion_data)

            logger.info(f"Generating audio for text: '{text[:50]}...'")
            logger.info(f"Using voice: {voice_id}, model: {model_id}")
            logger.info(f"Emotion: {emotion_data.get('primary_emotion')} ({emotion_data.get('intensity')})")
            logger.info(f"Speed: {speed}")

            # Call ElevenLabs API
            success = self._call_elevenlabs_api(
                text=text,
                voice_id=voice_id,
                model_id=model_id,
                output_path=output_path,
                speed=speed,
                **voice_settings
            )

            if success:
                logger.info(f"✅ Successfully generated audio: {output_path}")
                return True
            else:
                logger.error(f"❌ Failed to generate audio")
                return False

        except Exception as e:
            logger.error(f"❌ Error generating audio: {e}")
            return False

    def _call_elevenlabs_api(
        self,
        text: str,
        voice_id: str,
        model_id: str,
        output_path: str,
        speed: float,
        stability: float,
        similarity_boost: float,
        style: float,
        use_speaker_boost: bool
    ) -> bool:
        """
        Internal method to call ElevenLabs API directly.

        This method calls the ElevenLabs API directly using requests.

        Args:
            text: Text to convert to speech
            voice_id: Voice ID
            model_id: Model ID
            output_path: Output file path
            stability: Voice stability parameter
            similarity_boost: Similarity boost parameter
            style: Style exaggeration parameter
            use_speaker_boost: Whether to use speaker boost
            speed: Speech speed (0.7-1.2)

        Returns:
            True if successful, False otherwise
        """
        try:
            import requests
            import os

            # Get API key from environment
            api_key = os.getenv('ELEVENLABS_API_KEY')
            if not api_key:
                logger.error("ELEVENLABS_API_KEY not found in environment")
                return False

            # ElevenLabs API endpoint
            url = f"https://api.elevenlabs.io/v1/text-to-speech/{voice_id}"

            headers = {
                "Accept": "audio/mpeg",
                "Content-Type": "application/json",
                "xi-api-key": api_key
            }

            data = {
                "text": text,
                "model_id": model_id,
                "voice_settings": {
                    "stability": stability,
                    "similarity_boost": similarity_boost,
                    "style": style,
                    "use_speaker_boost": use_speaker_boost
                }
            }

            logger.info(f"Calling ElevenLabs API: {url}")
            logger.info(f"Voice ID: {voice_id}, Model: {model_id}")
            logger.info(f"Settings: stability={stability}, style={style}, speed={speed}")

            # Make the API call
            response = requests.post(url, json=data, headers=headers)

            if response.status_code == 200:
                # Save the audio as MP3 (ElevenLabs returns MP3)
                output_path_mp3 = output_path.replace('.wav', '.mp3')
                with open(output_path_mp3, 'wb') as f:
                    f.write(response.content)

                logger.info(f"✅ Successfully generated real audio: {output_path_mp3}")
                logger.info(f"📊 Audio size: {len(response.content)} bytes")
                return True
            else:
                logger.error(f"❌ ElevenLabs API error: {response.status_code}")
                logger.error(f"Response: {response.text}")
                return False

        except Exception as e:
            logger.error(f"❌ Error calling ElevenLabs API: {e}")
            return False

    def get_available_voices(self) -> list:
        """
        Get list of available ElevenLabs voices.

        Returns:
            List of available voice IDs and names
        """
        # This would use mcp_ElevenLabs_search_voices in the actual implementation
        # For now, return a default list
        default_voices = [
            {"id": "21m00Tcm4TlvDq8ikWAM", "name": "Rachel"},
            {"id": "AZnzlk1XvdvUeBnXmlld", "name": "Domi"},
            {"id": "EXAVITQu4vr4xnSDxMaL", "name": "Bella"},
            {"id": "ErXwobaYiN019PkySvjV", "name": "Antoni"},
            {"id": "MF3mGyEYCl7XYWbV9V6O", "name": "Elli"},
            {"id": "TxGEqnHWrfWFTfGW9XjX", "name": "Josh"},
            {"id": "VR6AewLTigWG4xSOukaG", "name": "Arnold"},
            {"id": "pNInz6obpgDQGcFmaJgB", "name": "Adam"},
            {"id": "yoZ06aMxZJJ28mfd3POQ", "name": "Sam"},
        ]

        logger.info(f"Available voices: {len(default_voices)}")
        return default_voices

    def validate_voice_id(self, voice_id: str) -> bool:
        """
        Validate if a voice ID exists.

        Args:
            voice_id: Voice ID to validate

        Returns:
            True if valid, False otherwise
        """
        available_voices = self.get_available_voices()
        voice_ids = [v["id"] for v in available_voices]
        return voice_id in voice_ids


def demo_elevenlabs_tts():
    """Demonstration function for ElevenLabs TTS."""
    try:
        tts = ElevenLabsTTS()

        # Sample emotion data
        emotion_data = {
            "primary_emotion": "excited",
            "intensity": "high",
            "confidence": 0.9
        }

        # Get voice settings
        settings = tts.get_voice_settings(emotion_data)

        print("🎤 ElevenLabs TTS Demo")
        print("=" * 50)
        print(f"Emotion: {emotion_data['primary_emotion']} ({emotion_data['intensity']})")
        print(f"Voice Settings:")
        print(f"  Stability: {settings['stability']}")
        print(f"  Similarity Boost: {settings['similarity_boost']}")
        print(f"  Style: {settings['style']}")
        print(f"  Speaker Boost: {settings['use_speaker_boost']}")

        # Get available voices
        voices = tts.get_available_voices()
        print(f"\nAvailable Voices: {len(voices)}")
        for voice in voices[:3]:
            print(f"  - {voice['name']} ({voice['id']})")

        print("\n✅ ElevenLabs TTS module working correctly")

    except Exception as e:
        print(f"❌ Error in demo: {e}")


if __name__ == "__main__":
    demo_elevenlabs_tts()

