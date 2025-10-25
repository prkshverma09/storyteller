"""
SSML Generator Module for Audio Drama Generation

This module generates SSML tags based on emotion analysis to enhance
the expressiveness of text-to-speech audio generation.
"""

import re
import logging
from typing import Dict, Any, List, Optional

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class SSMLGenerator:
    """
    Generates SSML tags based on emotion analysis for enhanced TTS.
    """
    
    def __init__(self):
        """Initialize the SSML generator."""
        # Define emotion-to-SSML mapping
        self.emotion_ssml_mapping = {
            "happy": {
                "break_duration": "short",
                "emphasis_level": "moderate",
                "pause_pattern": "minimal"
            },
            "excited": {
                "break_duration": "short", 
                "emphasis_level": "strong",
                "pause_pattern": "minimal"
            },
            "sad": {
                "break_duration": "long",
                "emphasis_level": "weak",
                "pause_pattern": "extended"
            },
            "angry": {
                "break_duration": "none",
                "emphasis_level": "strong",
                "pause_pattern": "minimal"
            },
            "fearful": {
                "break_duration": "medium",
                "emphasis_level": "moderate",
                "pause_pattern": "hesitant"
            },
            "calm": {
                "break_duration": "medium",
                "emphasis_level": "weak",
                "pause_pattern": "natural"
            },
            "neutral": {
                "break_duration": "medium",
                "emphasis_level": "none",
                "pause_pattern": "standard"
            }
        }
        
        # Break duration mapping (in seconds)
        self.break_durations = {
            "none": 0,
            "short": 0.5,
            "medium": 1.0,
            "long": 2.0
        }
    
    def generate_ssml_tags(self, text: str, emotion_data: Dict[str, Any]) -> str:
        """
        Generate SSML-enhanced text based on emotion analysis.
        
        Args:
            text: The original text to enhance
            emotion_data: Emotion analysis results from EmotionAnalyzer
            
        Returns:
            SSML-enhanced text string
        """
        try:
            # Clean the text first (remove emotional cues in parentheses)
            cleaned_text = self._clean_text(text)
            
            # Get emotion-specific SSML settings
            primary_emotion = emotion_data.get("primary_emotion", "neutral")
            intensity = emotion_data.get("intensity", "medium")
            ssml_recommendations = emotion_data.get("ssml_recommendations", {})
            
            # Start with the cleaned text
            ssml_text = cleaned_text
            
            # Add break tags based on emotion and punctuation
            ssml_text = self._add_break_tags(ssml_text, emotion_data)
            
            # Add emphasis tags for important words
            ssml_text = self._add_emphasis_tags(ssml_text, emotion_data)
            
            # Add phoneme tags if pronunciation guidance is provided
            ssml_text = self._add_phoneme_tags(ssml_text, emotion_data)
            
            # Wrap in speak tag if not already wrapped
            if not ssml_text.strip().startswith("<speak>"):
                ssml_text = f"<speak>{ssml_text}</speak>"
            
            logger.info(f"Generated SSML for emotion '{primary_emotion}' ({intensity})")
            return ssml_text
            
        except Exception as e:
            logger.error(f"Error generating SSML tags: {e}")
            # Return original text wrapped in speak tag as fallback
            return f"<speak>{self._clean_text(text)}</speak>"
    
    def _clean_text(self, text: str) -> str:
        """
        Clean text by removing emotional cues in parentheses.
        
        Args:
            text: Original text
            
        Returns:
            Cleaned text
        """
        # Remove emotional cues like "(excited)", "(sad voice)", etc.
        cleaned = re.sub(r'\([^)]*\)', '', text)
        
        # Clean up extra whitespace
        cleaned = re.sub(r'\s+', ' ', cleaned)
        
        return cleaned.strip()
    
    def _add_break_tags(self, text: str, emotion_data: Dict[str, Any]) -> str:
        """
        Add break tags based on emotion and punctuation patterns.
        
        Args:
            text: Text to add breaks to
            emotion_data: Emotion analysis data
            
        Returns:
            Text with break tags added
        """
        primary_emotion = emotion_data.get("primary_emotion", "neutral")
        intensity = emotion_data.get("intensity", "medium")
        ssml_recommendations = emotion_data.get("ssml_recommendations", {})
        
        # Get recommended break duration
        recommended_duration = ssml_recommendations.get("break_duration", "medium")
        
        # Map emotion to break pattern
        emotion_settings = self.emotion_ssml_mapping.get(primary_emotion, self.emotion_ssml_mapping["neutral"])
        break_duration = emotion_settings["break_duration"]
        
        # Override with recommendation if provided
        if recommended_duration in self.break_durations:
            break_duration = recommended_duration
        
        # Adjust break duration based on intensity
        if intensity == "high":
            if break_duration == "short":
                break_duration = "none"
            elif break_duration == "medium":
                break_duration = "short"
        elif intensity == "low":
            if break_duration == "short":
                break_duration = "medium"
            elif break_duration == "medium":
                break_duration = "long"
        
        # Add breaks after punctuation
        text_with_breaks = self._insert_punctuation_breaks(text, break_duration)
        
        # Add contextual breaks based on emotion
        text_with_breaks = self._insert_contextual_breaks(text_with_breaks, emotion_data)
        
        return text_with_breaks
    
    def _insert_punctuation_breaks(self, text: str, break_duration: str) -> str:
        """
        Insert break tags after punctuation marks.
        
        Args:
            text: Text to process
            break_duration: Duration of breaks to insert
            
        Returns:
            Text with punctuation breaks
        """
        if break_duration == "none":
            return text
        
        duration_seconds = self.break_durations[break_duration]
        
        # Add breaks after periods, exclamation marks, and question marks
        text = re.sub(r'([.!?])\s*', f'\\1<break time="{duration_seconds}s"/> ', text)
        
        # Add shorter breaks after commas and semicolons
        if duration_seconds > 0.5:
            shorter_duration = duration_seconds * 0.5
            text = re.sub(r'([,;])\s*', f'\\1<break time="{shorter_duration}s"/> ', text)
        
        return text
    
    def _insert_contextual_breaks(self, text: str, emotion_data: Dict[str, Any]) -> str:
        """
        Insert contextual breaks based on emotion and content.
        
        Args:
            text: Text to process
            emotion_data: Emotion analysis data
            
        Returns:
            Text with contextual breaks
        """
        primary_emotion = emotion_data.get("primary_emotion", "neutral")
        pause_suggestions = emotion_data.get("prosody_suggestions", {}).get("pause_suggestions", [])
        
        # Add breaks based on pause suggestions
        for suggestion in pause_suggestions:
            if isinstance(suggestion, str) and "pause" in suggestion.lower():
                # Extract pause duration if specified
                duration_match = re.search(r'(\d+(?:\.\d+)?)\s*s', suggestion)
                if duration_match:
                    duration = duration_match.group(1)
                    # Find appropriate place to insert pause (after sentences)
                    text = re.sub(r'([.!?])\s*', f'\\1<break time="{duration}s"/> ', text, count=1)
        
        # Emotion-specific contextual breaks
        if primary_emotion in ["sad", "fearful"]:
            # Add longer pauses before dramatic words
            dramatic_words = ["help", "scared", "afraid", "worried", "crying"]
            for word in dramatic_words:
                if word.lower() in text.lower():
                    pattern = f'\\b({re.escape(word)})\\b'
                    text = re.sub(pattern, r'<break time="0.8s"/>\1', text, flags=re.IGNORECASE)
        
        elif primary_emotion in ["angry", "excited"]:
            # Minimal pauses, but add emphasis breaks
            pass  # Handled by emphasis tags
        
        return text
    
    def _add_emphasis_tags(self, text: str, emotion_data: Dict[str, Any]) -> str:
        """
        Add emphasis tags for important words.
        
        Args:
            text: Text to process
            emotion_data: Emotion analysis data
            
        Returns:
            Text with emphasis tags
        """
        emphasis_words = emotion_data.get("ssml_recommendations", {}).get("emphasis_words", [])
        primary_emotion = emotion_data.get("primary_emotion", "neutral")
        intensity = emotion_data.get("intensity", "medium")
        
        # Determine emphasis level based on emotion and intensity
        if primary_emotion in ["angry", "excited"] and intensity == "high":
            emphasis_level = "strong"
        elif primary_emotion in ["happy", "fearful"] and intensity == "high":
            emphasis_level = "moderate"
        else:
            emphasis_level = "reduced"
        
        # Add emphasis to specified words (but skip automatic emphasis to avoid duplicates)
        if emphasis_words:
            for word in emphasis_words:
                if word.lower() in text.lower():
                    # Use case-insensitive replacement with capturing group
                    pattern = f'\\b({re.escape(word)})\\b'
                    replacement = f'<emphasis level="{emphasis_level}">\\1</emphasis>'
                    text = re.sub(pattern, replacement, text, flags=re.IGNORECASE, count=1)
        
        return text
    
    def _add_automatic_emphasis(self, text: str, emotion: str, intensity: str) -> str:
        """
        Add automatic emphasis based on emotion patterns.
        
        Args:
            text: Text to process
            emotion: Primary emotion
            intensity: Emotion intensity
            
        Returns:
            Text with automatic emphasis
        """
        # Only add automatic emphasis if no emphasis words were specified
        # This prevents double emphasis
        return text
        
        return text
    
    def _add_phoneme_tags(self, text: str, emotion_data: Dict[str, Any]) -> str:
        """
        Add phoneme tags for pronunciation guidance.
        
        Args:
            text: Text to process
            emotion_data: Emotion analysis data
            
        Returns:
            Text with phoneme tags
        """
        pronunciation_notes = emotion_data.get("ssml_recommendations", {}).get("pronunciation_notes", [])
        
        # For now, we'll implement basic phoneme support
        # This would need to be expanded based on specific pronunciation needs
        
        for note in pronunciation_notes:
            if isinstance(note, str) and "pronounce" in note.lower():
                # Extract word and pronunciation from note
                # This is a simplified implementation
                logger.info(f"Pronunciation note: {note}")
        
        return text
    
    def validate_ssml(self, ssml_text: str) -> bool:
        """
        Validate SSML syntax.
        
        Args:
            ssml_text: SSML text to validate
            
        Returns:
            True if valid, False otherwise
        """
        try:
            # Check for proper speak tag wrapping
            if not ssml_text.strip().startswith("<speak>") or not ssml_text.strip().endswith("</speak>"):
                logger.warning("SSML text should be wrapped in <speak> tags")
                return False
            
            # Check for unclosed tags
            open_tags = re.findall(r'<([^/>]+)>', ssml_text)
            close_tags = re.findall(r'</([^>]+)>', ssml_text)
            
            # Simple validation - check if all open tags have corresponding close tags
            for tag in open_tags:
                if tag not in ["speak", "break", "emphasis", "phoneme"]:  # Self-closing or special tags
                    if tag not in close_tags:
                        logger.warning(f"Unclosed tag: {tag}")
                        return False
            
            return True
            
        except Exception as e:
            logger.error(f"Error validating SSML: {e}")
            return False
    
    def get_ssml_summary(self, ssml_text: str) -> Dict[str, Any]:
        """
        Get a summary of SSML tags used in the text.
        
        Args:
            ssml_text: SSML text to analyze
            
        Returns:
            Dictionary with SSML tag summary
        """
        break_tags = re.findall(r'<break[^>]*>', ssml_text)
        emphasis_tags = re.findall(r'<emphasis[^>]*>', ssml_text)
        phoneme_tags = re.findall(r'<phoneme[^>]*>', ssml_text)
        
        return {
            "total_breaks": len(break_tags),
            "total_emphasis": len(emphasis_tags),
            "total_phoneme": len(phoneme_tags),
            "break_durations": [re.search(r'time="([^"]*)"', tag) for tag in break_tags if re.search(r'time="([^"]*)"', tag)],
            "emphasis_levels": [re.search(r'level="([^"]*)"', tag) for tag in emphasis_tags if re.search(r'level="([^"]*)"', tag)]
        }


def demo_ssml_generation():
    """Demonstration function for SSML generation."""
    generator = SSMLGenerator()
    
    # Sample emotion data
    sample_emotions = [
        {
            "primary_emotion": "excited",
            "intensity": "high",
            "ssml_recommendations": {
                "break_duration": "short",
                "emphasis_words": ["amazing", "incredible"]
            }
        },
        {
            "primary_emotion": "sad",
            "intensity": "medium",
            "ssml_recommendations": {
                "break_duration": "long",
                "emphasis_words": ["help", "scared"]
            }
        },
        {
            "primary_emotion": "angry",
            "intensity": "high",
            "ssml_recommendations": {
                "break_duration": "none",
                "emphasis_words": ["no", "stop"]
            }
        }
    ]
    
    sample_texts = [
        "I am so excited! This is amazing and incredible!",
        "(Sad voice) Please help me, I'm scared and alone.",
        "No! Stop! I won't do that!"
    ]
    
    print("🎭 SSML Generation Demo")
    print("=" * 50)
    
    for i, (text, emotion_data) in enumerate(zip(sample_texts, sample_emotions)):
        print(f"\nExample {i+1}: {text}")
        print(f"Emotion: {emotion_data['primary_emotion']} ({emotion_data['intensity']})")
        
        ssml_text = generator.generate_ssml_tags(text, emotion_data)
        print(f"SSML: {ssml_text}")
        
        # Validate SSML
        is_valid = generator.validate_ssml(ssml_text)
        print(f"Valid SSML: {is_valid}")
        
        # Get summary
        summary = generator.get_ssml_summary(ssml_text)
        print(f"Summary: {summary['total_breaks']} breaks, {summary['total_emphasis']} emphasis")


if __name__ == "__main__":
    demo_ssml_generation()
