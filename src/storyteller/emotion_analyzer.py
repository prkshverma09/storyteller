"""
Emotion Analysis Module for Audio Drama Generation

This module uses Google Gemini to analyze dialogue emotions and provide
contextual information for SSML generation and voice parameter adjustment.
"""

import os
import json
import logging
from typing import List, Dict, Any, Optional
import google.generativeai as genai
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class EmotionAnalyzer:
    """
    Analyzes dialogue emotions using Google Gemini for enhanced TTS generation.
    """
    
    def __init__(self):
        """Initialize the emotion analyzer with Google Gemini."""
        self.api_key = os.getenv("GOOGLE_API_KEY")
        if not self.api_key:
            raise ValueError("GOOGLE_API_KEY environment variable is required.")
        
        genai.configure(api_key=self.api_key)
        self.model = genai.GenerativeModel('gemini-2.0-flash-001')
        
        # Define emotion categories and their characteristics
        self.emotion_categories = {
            "happy": {"keywords": ["happy", "joy", "excited", "cheerful", "delighted", "amazing", "wonderful"]},
            "sad": {"keywords": ["sad", "crying", "sobbing", "worried", "scared", "afraid", "disappointed"]},
            "angry": {"keywords": ["angry", "mad", "furious", "yelled", "snapped", "shouted", "frustrated"]},
            "excited": {"keywords": ["excited", "thrilled", "amazing", "incredible", "fantastic", "wow"]},
            "fearful": {"keywords": ["scared", "afraid", "terrified", "worried", "nervous", "frightened"]},
            "calm": {"keywords": ["calm", "peaceful", "relaxed", "gentle", "soft", "quiet"]},
            "neutral": {"keywords": ["said", "replied", "asked", "told", "explained", "mentioned"]}
        }
    
    def analyze_dialogue_emotion(self, line: str, context: List[str] = None) -> Dict[str, Any]:
        """
        Analyze a single dialogue line for emotional content.
        
        Args:
            line: The dialogue line to analyze
            context: List of surrounding dialogue lines for context
            
        Returns:
            Dictionary containing emotion analysis results
        """
        try:
            # Prepare context for analysis
            context_text = ""
            if context:
                context_text = f"\nContext (surrounding lines):\n" + "\n".join(context)
            
            prompt = f"""
You are an expert emotion analyst for audio drama production. Analyze the following dialogue line and determine its emotional characteristics.

Dialogue line: "{line}"
{context_text}

Please analyze this dialogue and return a JSON response with the following structure:
{{
    "primary_emotion": "one of: happy, sad, angry, excited, fearful, calm, neutral",
    "intensity": "low, medium, or high",
    "secondary_emotions": ["list of additional emotions if any"],
    "emotional_cues": ["specific words or phrases that indicate emotion"],
    "prosody_suggestions": {{
        "pitch_adjustment": "higher, lower, or normal",
        "rate_adjustment": "faster, slower, or normal", 
        "volume_adjustment": "louder, softer, or normal",
        "pause_suggestions": ["where to add pauses and duration"]
    }},
    "ssml_recommendations": {{
        "break_duration": "short (0.5s), medium (1.0s), long (2.0s), or none",
        "emphasis_words": ["words that should be emphasized"],
        "pronunciation_notes": ["any pronunciation guidance if needed"]
    }},
    "confidence": 0.0-1.0
}}

Consider:
1. The literal meaning of the words
2. Any emotional cues in parentheses like "(excited)" or "(sad voice)"
3. The context of surrounding dialogue
4. Natural speech patterns and emotional flow
5. The character's likely emotional state

Return ONLY the JSON response, no additional text.
"""
            
            response = self.model.generate_content(
                prompt,
                generation_config=genai.types.GenerationConfig(
                    temperature=0.3,  # Lower temperature for more consistent analysis
                    max_output_tokens=1000,
                )
            )
            
            # Parse the JSON response
            response_text = response.text.strip()
            
            # Clean up the response if it has markdown formatting
            if response_text.startswith("```json"):
                response_text = response_text[7:]
            if response_text.endswith("```"):
                response_text = response_text[:-3]
            
            response_text = response_text.strip()
            
            # Parse JSON
            emotion_data = json.loads(response_text)
            
            # Validate the response structure
            required_fields = ["primary_emotion", "intensity", "prosody_suggestions", "ssml_recommendations"]
            for field in required_fields:
                if field not in emotion_data:
                    logger.warning(f"Missing field '{field}' in emotion analysis response")
                    emotion_data[field] = self._get_default_value(field)
            
            logger.info(f"Analyzed emotion for line: '{line[:50]}...' -> {emotion_data['primary_emotion']} ({emotion_data['intensity']})")
            return emotion_data
            
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse emotion analysis JSON: {e}")
            return self._get_fallback_emotion_data(line)
        except Exception as e:
            logger.error(f"Error analyzing dialogue emotion: {e}")
            return self._get_fallback_emotion_data(line)
    
    def analyze_script_emotions(self, script: List[Dict[str, str]]) -> List[Dict[str, Any]]:
        """
        Analyze emotions for an entire script with character progression awareness.
        
        Args:
            script: List of dictionaries with 'character' and 'line' keys
            
        Returns:
            List of emotion analysis results for each line
        """
        logger.info(f"Starting emotion analysis for {len(script)} dialogue lines")
        
        emotion_results = []
        
        for i, entry in enumerate(script):
            line = entry["line"]
            character = entry["character"]
            
            # Get context (2 lines before and after)
            context_start = max(0, i - 2)
            context_end = min(len(script), i + 3)
            context_lines = [script[j]["line"] for j in range(context_start, context_end) if j != i]
            
            # Analyze the line
            emotion_data = self.analyze_dialogue_emotion(line, context_lines)
            
            # Add character and line index information
            emotion_data["character"] = character
            emotion_data["line_index"] = i
            emotion_data["original_line"] = line
            
            emotion_results.append(emotion_data)
            
            # Log progress every 10 lines
            if (i + 1) % 10 == 0:
                logger.info(f"Processed {i + 1}/{len(script)} lines")
        
        logger.info(f"Completed emotion analysis for {len(script)} lines")
        return emotion_results
    
    def _get_default_value(self, field: str) -> Any:
        """Get default values for missing fields."""
        defaults = {
            "primary_emotion": "neutral",
            "intensity": "medium",
            "secondary_emotions": [],
            "emotional_cues": [],
            "prosody_suggestions": {
                "pitch_adjustment": "normal",
                "rate_adjustment": "normal",
                "volume_adjustment": "normal",
                "pause_suggestions": []
            },
            "ssml_recommendations": {
                "break_duration": "medium",
                "emphasis_words": [],
                "pronunciation_notes": []
            },
            "confidence": 0.5
        }
        return defaults.get(field, None)
    
    def _get_fallback_emotion_data(self, line: str) -> Dict[str, Any]:
        """Get fallback emotion data when analysis fails."""
        logger.warning(f"Using fallback emotion analysis for line: '{line[:50]}...'")
        
        # Simple keyword-based fallback
        line_lower = line.lower()
        
        # Check for emotional cues in parentheses
        if "(sad" in line_lower or "(crying" in line_lower:
            primary_emotion = "sad"
            intensity = "high"
        elif "(excited" in line_lower or "(happy" in line_lower:
            primary_emotion = "excited"
            intensity = "high"
        elif "(angry" in line_lower or "(mad" in line_lower:
            primary_emotion = "angry"
            intensity = "high"
        elif "(scared" in line_lower or "(afraid" in line_lower:
            primary_emotion = "fearful"
            intensity = "high"
        else:
            primary_emotion = "neutral"
            intensity = "medium"
        
        return {
            "primary_emotion": primary_emotion,
            "intensity": intensity,
            "secondary_emotions": [],
            "emotional_cues": [],
            "prosody_suggestions": {
                "pitch_adjustment": "normal",
                "rate_adjustment": "normal",
                "volume_adjustment": "normal",
                "pause_suggestions": []
            },
            "ssml_recommendations": {
                "break_duration": "medium",
                "emphasis_words": [],
                "pronunciation_notes": []
            },
            "confidence": 0.3,
            "character": "unknown",
            "line_index": 0,
            "original_line": line
        }
    
    def get_emotion_summary(self, emotion_results: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Generate a summary of emotions across the entire script.
        
        Args:
            emotion_results: List of emotion analysis results
            
        Returns:
            Dictionary containing emotion summary statistics
        """
        emotion_counts = {}
        intensity_counts = {}
        character_emotions = {}
        
        for result in emotion_results:
            emotion = result["primary_emotion"]
            intensity = result["intensity"]
            character = result["character"]
            
            # Count emotions
            emotion_counts[emotion] = emotion_counts.get(emotion, 0) + 1
            intensity_counts[intensity] = intensity_counts.get(intensity, 0) + 1
            
            # Track character emotions
            if character not in character_emotions:
                character_emotions[character] = {}
            character_emotions[character][emotion] = character_emotions[character].get(emotion, 0) + 1
        
        return {
            "total_lines": len(emotion_results),
            "emotion_distribution": emotion_counts,
            "intensity_distribution": intensity_counts,
            "character_emotions": character_emotions,
            "most_common_emotion": max(emotion_counts, key=emotion_counts.get) if emotion_counts else "neutral"
        }


def demo_emotion_analysis():
    """Demonstration function for emotion analysis."""
    analyzer = EmotionAnalyzer()
    
    # Sample dialogue lines
    sample_lines = [
        "I'm so excited to see you!",
        "(Sad voice) I guess I'll just go home.",
        "Aww come on. We still have time for another game.",
        "(Yelling) That's unacceptable!",
        "Please help me, I'm scared."
    ]
    
    print("🎭 Emotion Analysis Demo")
    print("=" * 50)
    
    for i, line in enumerate(sample_lines):
        print(f"\nLine {i+1}: {line}")
        emotion_data = analyzer.analyze_dialogue_emotion(line)
        print(f"Emotion: {emotion_data['primary_emotion']} ({emotion_data['intensity']})")
        print(f"Confidence: {emotion_data['confidence']}")
        print(f"SSML Break: {emotion_data['ssml_recommendations']['break_duration']}")


if __name__ == "__main__":
    demo_emotion_analysis()
