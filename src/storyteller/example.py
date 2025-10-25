import os
import re
import wave
import json
from typing import List, Dict, Any
from deepgram import DeepgramClient
import google.generativeai as genai
from dotenv import load_dotenv
from .image_generator import StoryImageGenerator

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

# 2. Comprehensive Voice Database with Deepgram Aura Models
# Based on gender, age, and characteristics
VOICE_DATABASE = {
    # Feminine voices
    "aura-asteria-en": {
        "gender": "feminine",
        "age_group": "adult",
        "accent": "american",
        "characteristics": ["clear", "confident", "knowledgeable", "energetic"],
        "use_cases": ["advertising", "narration", "authority figures"]
    },
    "aura-luna-en": {
        "gender": "feminine",
        "age_group": "young_adult",
        "accent": "american",
        "characteristics": ["friendly", "natural", "engaging"],
        "use_cases": ["interactive", "young characters", "friendly narration"]
    },
    "aura-stella-en": {
        "gender": "feminine",
        "age_group": "adult",
        "accent": "american",
        "characteristics": ["clear", "professional", "engaging"],
        "use_cases": ["customer_service", "professional", "mature characters"]
    },
    "aura-athena-en": {
        "gender": "feminine",
        "age_group": "mature",
        "accent": "british",
        "characteristics": ["calm", "smooth", "professional"],
        "use_cases": ["storytelling", "wise characters", "narrators"]
    },
    "aura-hera-en": {
        "gender": "feminine",
        "age_group": "adult",
        "accent": "american",
        "characteristics": ["smooth", "warm", "professional"],
        "use_cases": ["informative", "motherly", "caring characters"]
    },

    # Masculine voices
    "aura-orion-en": {
        "gender": "masculine",
        "age_group": "adult",
        "accent": "american",
        "characteristics": ["approachable", "comfortable", "calm", "polite"],
        "use_cases": ["informative", "friendly", "young adult male"]
    },
    "aura-arcas-en": {
        "gender": "masculine",
        "age_group": "adult",
        "accent": "american",
        "characteristics": ["natural", "smooth", "clear", "comfortable"],
        "use_cases": ["customer_service", "casual", "everyday characters"]
    },
    "aura-perseus-en": {
        "gender": "masculine",
        "age_group": "adult",
        "accent": "american",
        "characteristics": ["confident", "professional", "clear"],
        "use_cases": ["customer_service", "authority", "professional"]
    },
    "aura-angus-en": {
        "gender": "masculine",
        "age_group": "adult",
        "accent": "irish",
        "characteristics": ["warm", "friendly", "natural"],
        "use_cases": ["storytelling", "fatherly", "wise characters"]
    },
    "aura-orpheus-en": {
        "gender": "masculine",
        "age_group": "adult",
        "accent": "american",
        "characteristics": ["professional", "clear", "confident", "trustworthy"],
        "use_cases": ["customer_service", "storytelling", "narrators"]
    },
    "aura-helios-en": {
        "gender": "masculine",
        "age_group": "adult",
        "accent": "british",
        "characteristics": ["professional", "clear", "confident"],
        "use_cases": ["customer_service", "authority", "professional"]
    },
    "aura-zeus-en": {
        "gender": "masculine",
        "age_group": "mature",
        "accent": "american",
        "characteristics": ["deep", "trustworthy", "smooth"],
        "use_cases": ["ivr", "authority", "mature male characters"]
    }
}

# Default voice map (will be dynamically generated)
VOICE_MAP = {
    "NARRATOR": "aura-athena-en",  # Wise, calm narrator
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

def clean_text(text, preserve_emotions=True):
    """
    Clean text for TTS processing, extracting emotional cues for SSML parameters.
    
    Args:
        text (str): The text to clean
        preserve_emotions (bool): Whether to extract emotional cues for SSML
    
    Returns:
        tuple: (cleaned_text, ssml_params) where ssml_params is a dict of SSML parameters
    """
    # Always remove emotional cues from the spoken text
    emotional_cues = re.findall(r'\(([^)]+)\)', text)
    cleaned_text = re.sub(r'\([^)]*\)', '', text).strip()
    
    if not preserve_emotions or not emotional_cues:
        return cleaned_text, {}
    
    # Convert emotional cues to SSML parameters
    ssml_params = convert_emotions_to_ssml_params(emotional_cues)
    
    return cleaned_text, ssml_params

def convert_emotions_to_ssml_params(emotional_cues):
    """
    Convert emotional cues to SSML parameters for Deepgram TTS.
    
    Args:
        emotional_cues (list): List of emotional cue strings
    
    Returns:
        dict: SSML parameters (pitch, rate, volume)
    """
    if not emotional_cues:
        return {}
    
    # Combine all emotional cues
    combined_emotion = ' '.join(emotional_cues).lower()
    
    # Default SSML parameters
    ssml_params = {
        'pitch': 'medium',
        'rate': 'medium', 
        'volume': 'medium'
    }
    
    # Map emotions to SSML parameters
    emotion_mappings = {
        # Excited emotions - high pitch, fast rate
        'excited': {'pitch': 'high', 'rate': 'fast'},
        'happy': {'pitch': 'high', 'rate': 'fast'},
        'cheerful': {'pitch': 'high', 'rate': 'fast'},
        'enthusiastic': {'pitch': 'high', 'rate': 'fast'},
        'playful': {'pitch': 'high', 'rate': 'fast'},
        
        # Sad emotions - low pitch, slow rate
        'sad': {'pitch': 'low', 'rate': 'slow'},
        'disappointed': {'pitch': 'low', 'rate': 'slow'},
        'bored': {'pitch': 'low', 'rate': 'slow'},
        'tired': {'pitch': 'low', 'rate': 'slow'},
        'gloomy': {'pitch': 'low', 'rate': 'slow'},
        
        # Nervous emotions - fast rate
        'nervous': {'rate': 'fast'},
        'anxious': {'rate': 'fast'},
        'worried': {'rate': 'fast'},
        'scared': {'rate': 'fast'},
        'frightened': {'rate': 'fast'},
        
        # Calm emotions - slow rate
        'calm': {'rate': 'slow'},
        'gentle': {'rate': 'slow'},
        'reassuring': {'rate': 'slow'},
        'serious': {'rate': 'slow'},
        
        # Loud emotions - loud volume, fast rate
        'yelling': {'volume': 'loud', 'rate': 'fast'},
        'shouting': {'volume': 'loud', 'rate': 'fast'},
        'angry': {'volume': 'loud', 'rate': 'fast'},
        'furious': {'volume': 'loud', 'rate': 'fast'},
        
        # Quiet emotions - soft volume
        'whispering': {'volume': 'soft'},
        'whisper': {'volume': 'soft'},
        'quiet': {'volume': 'soft'},
        'mumbling': {'volume': 'soft'},
        
        # Confident emotions - medium-high pitch
        'confident': {'pitch': 'medium-high'},
        'determined': {'pitch': 'medium-high'},
        'uncertain': {'pitch': 'low', 'rate': 'slow'},
        'hopeful': {'pitch': 'medium-high'},
    }
    
    # Apply emotion mappings
    for emotion, params in emotion_mappings.items():
        if emotion in combined_emotion:
            ssml_params.update(params)
    
    # Handle intensity modifiers
    if 'very' in combined_emotion or 'extremely' in combined_emotion:
        # Amplify the effects
        if ssml_params['pitch'] == 'high':
            ssml_params['pitch'] = 'x-high'
        elif ssml_params['pitch'] == 'low':
            ssml_params['pitch'] = 'x-low'
        if ssml_params['rate'] == 'fast':
            ssml_params['rate'] = 'x-fast'
        elif ssml_params['rate'] == 'slow':
            ssml_params['rate'] = 'x-slow'
        if ssml_params['volume'] == 'loud':
            ssml_params['volume'] = 'x-loud'
        elif ssml_params['volume'] == 'soft':
            ssml_params['volume'] = 'x-soft'
    
    elif 'slightly' in combined_emotion or 'a little' in combined_emotion:
        # Reduce the effects
        if ssml_params['pitch'] == 'high':
            ssml_params['pitch'] = 'medium-high'
        elif ssml_params['pitch'] == 'low':
            ssml_params['pitch'] = 'medium-low'
        if ssml_params['rate'] == 'fast':
            ssml_params['rate'] = 'medium-fast'
        elif ssml_params['rate'] == 'slow':
            ssml_params['rate'] = 'medium-slow'
    
    return ssml_params

def create_ssml_text(text, ssml_params):
    """
    Create SSML formatted text with emotional parameters for Deepgram TTS.
    
    Args:
        text (str): The text to speak
        ssml_params (dict): SSML parameters (pitch, rate, volume)
    
    Returns:
        str: SSML formatted text
    """
    if not ssml_params:
        return text
    
    # Create prosody tag with parameters
    prosody_attrs = []
    for param, value in ssml_params.items():
        if value != 'medium':  # Skip default values
            prosody_attrs.append(f'{param}="{value}"')
    
    if not prosody_attrs:
        return text
    
    prosody_attr_string = ' '.join(prosody_attrs)
    return f'<speak><prosody {prosody_attr_string}>{text}</prosody></speak>'

def identify_characters(drama_script: List[Dict[str, str]]) -> Dict[str, Dict[str, Any]]:
    """
    Identify unique characters from the drama script and analyze their characteristics.

    Args:
        drama_script: List of dictionaries with 'character' and 'line' keys

    Returns:
        Dictionary mapping character names to their characteristics
    """
    characters = {}

    for entry in drama_script:
        character_name = entry["character"].upper().strip()
        line = entry["line"]

        if character_name not in characters:
            characters[character_name] = {
                "name": character_name,
                "lines": [],
                "line_count": 0,
                "estimated_gender": None,
                "estimated_age": None,
                "characteristics": []
            }

        characters[character_name]["lines"].append(line)
        characters[character_name]["line_count"] += 1

    # Analyze each character to estimate gender and age
    for char_name, char_data in characters.items():
        char_data["estimated_gender"] = estimate_character_gender(char_name, char_data["lines"])
        char_data["estimated_age"] = estimate_character_age(char_name, char_data["lines"])
        char_data["characteristics"] = analyze_character_traits(char_data["lines"])

    return characters

def estimate_character_gender(character_name: str, lines: List[str]) -> str:
    """
    Estimate character gender based on name patterns and dialogue context.
    """
    name_lower = character_name.lower()

    # Common male names
    male_names = ["james", "mark", "bob", "john", "mike", "david", "steve", "tom", "paul", "chris", "dan", "matt", "joe", "sam", "alex", "nick", "ben", "jake", "ryan", "adam"]
    # Common female names
    female_names = ["sally", "alice", "mary", "jane", "sarah", "lisa", "anna", "emma", "olivia", "sophia", "ava", "isabella", "mia", "charlotte", "amelia", "harper", "evelyn", "abigail", "emily", "elizabeth"]

    # Check if name contains common patterns
    if any(name in name_lower for name in male_names):
        return "masculine"
    elif any(name in name_lower for name in female_names):
        return "feminine"

    # Check for titles/roles that suggest gender
    if any(title in name_lower for title in ["dad", "father", "uncle", "brother", "son", "boy", "man", "mr", "sir", "captain", "officer"]):
        return "masculine"
    elif any(title in name_lower for title in ["mom", "mother", "aunt", "sister", "daughter", "girl", "woman", "mrs", "miss", "lady"]):
        return "feminine"

    # Default to unknown if we can't determine
    return "unknown"

def estimate_character_age(character_name: str, lines: List[str]) -> str:
    """
    Estimate character age based on name patterns and dialogue context.
    """
    name_lower = character_name.lower()

    # Check for age indicators in names/titles
    if any(indicator in name_lower for indicator in ["dad", "father", "mom", "mother", "captain", "officer", "mr", "mrs"]):
        return "mature"
    elif any(indicator in name_lower for indicator in ["boy", "girl", "kid", "child", "little"]):
        return "young"
    elif any(indicator in name_lower for indicator in ["teen", "teenager", "young"]):
        return "young_adult"

    # Analyze dialogue patterns for age clues
    all_text = " ".join(lines).lower()

    # Young character indicators
    if any(pattern in all_text for pattern in ["i'm scared", "i want", "can i", "please", "mommy", "daddy", "help me"]):
        return "young"

    # Mature character indicators
    if any(pattern in all_text for pattern in ["responsibility", "authority", "investigation", "papers", "sign", "contact"]):
        return "mature"

    # Default to adult
    return "adult"

def analyze_character_traits(lines: List[str]) -> List[str]:
    """
    Analyze character traits based on dialogue patterns.
    """
    traits = []
    all_text = " ".join(lines).lower()

    # Emotional traits
    if any(word in all_text for word in ["scared", "afraid", "worried", "nervous"]):
        traits.append("anxious")
    if any(word in all_text for word in ["excited", "happy", "joy", "amazing"]):
        traits.append("enthusiastic")
    if any(word in all_text for word in ["angry", "mad", "furious", "yelled"]):
        traits.append("aggressive")
    if any(word in all_text for word in ["calm", "don't worry", "it's okay"]):
        traits.append("calm")

    # Authority traits
    if any(word in all_text for word in ["authority", "police", "captain", "investigation"]):
        traits.append("authoritative")
    if any(word in all_text for word in ["help", "rescue", "save"]):
        traits.append("helpful")

    return traits

def create_intelligent_voice_map(characters: Dict[str, Dict[str, Any]]) -> Dict[str, str]:
    """
    Create an intelligent voice mapping based on character analysis.

    Args:
        characters: Dictionary of character data from identify_characters()

    Returns:
        Dictionary mapping character names to Deepgram voice models
    """
    voice_map = {}
    used_voices = set()

    # Sort characters by line count (more important characters get better voice matches)
    sorted_characters = sorted(characters.items(), key=lambda x: x[1]["line_count"], reverse=True)

    for char_name, char_data in sorted_characters:
        gender = char_data["estimated_gender"]
        age = char_data["estimated_age"]
        traits = char_data["characteristics"]

        # Find the best matching voice
        best_voice = find_best_voice_match(gender, age, traits, used_voices, char_name)
        voice_map[char_name] = best_voice
        used_voices.add(best_voice)

        print(f"🎭 {char_name}: {gender}/{age} -> {best_voice}")
        if traits:
            print(f"   Traits: {', '.join(traits)}")

    return voice_map

def find_best_voice_match(gender: str, age: str, traits: List[str], used_voices: set, char_name: str = None) -> str:
    """
    Find the best voice match for a character based on gender, age, and traits.
    """
    # Filter voices by gender
    if gender == "masculine":
        candidate_voices = {k: v for k, v in VOICE_DATABASE.items() if v["gender"] == "masculine"}
    elif gender == "feminine":
        candidate_voices = {k: v for k, v in VOICE_DATABASE.items() if v["gender"] == "feminine"}
    else:
        # If gender is unknown, use all voices
        candidate_voices = VOICE_DATABASE

    # Remove already used voices
    available_voices = {k: v for k, v in candidate_voices.items() if k not in used_voices}

    # If no available voices, use all voices (allow reuse)
    if not available_voices:
        available_voices = candidate_voices

    # Score voices based on age match and traits
    best_voice = None
    best_score = -1

    for voice_id, voice_data in available_voices.items():
        score = 0

        # Age matching
        if voice_data["age_group"] == age:
            score += 3
        elif (age == "young" and voice_data["age_group"] == "young_adult") or \
             (age == "young_adult" and voice_data["age_group"] == "adult"):
            score += 2
        elif (age == "mature" and voice_data["age_group"] == "adult"):
            score += 2

        # Trait matching
        for trait in traits:
            if trait in voice_data["characteristics"]:
                score += 1
            if trait in voice_data["use_cases"]:
                score += 1

        # Special cases
        if "authoritative" in traits and "authority" in voice_data["use_cases"]:
            score += 2
        if "calm" in traits and "calm" in voice_data["characteristics"]:
            score += 2
        if "storytelling" in voice_data["use_cases"] and char_name == "NARRATOR":
            score += 3

        if score > best_score:
            best_score = score
            best_voice = voice_id

    # Fallback to first available voice
    if not best_voice:
        best_voice = list(available_voices.keys())[0]

    return best_voice

def display_voice_mapping_summary(characters: Dict[str, Dict[str, Any]], voice_map: Dict[str, str]):
    """
    Display a comprehensive summary of the voice mapping.
    """
    print("\n" + "="*80)
    print("🎭 CHARACTER VOICE MAPPING SUMMARY")
    print("="*80)

    for char_name, char_data in characters.items():
        voice_id = voice_map.get(char_name, "unknown")
        voice_info = VOICE_DATABASE.get(voice_id, {})

        print(f"\n📝 {char_name}")
        print(f"   Lines: {char_data['line_count']}")
        print(f"   Gender: {char_data['estimated_gender']}")
        print(f"   Age: {char_data['estimated_age']}")
        if char_data['characteristics']:
            print(f"   Traits: {', '.join(char_data['characteristics'])}")

        print(f"   🎤 Voice: {voice_id}")
        if voice_info:
            print(f"      Gender: {voice_info.get('gender', 'unknown')}")
            print(f"      Age Group: {voice_info.get('age_group', 'unknown')}")
            print(f"      Accent: {voice_info.get('accent', 'unknown')}")
            print(f"      Characteristics: {', '.join(voice_info.get('characteristics', []))}")
            print(f"      Use Cases: {', '.join(voice_info.get('use_cases', []))}")

    print("\n" + "="*80)

def get_available_voices_by_gender(gender: str = None) -> Dict[str, Dict[str, Any]]:
    """
    Get available voices filtered by gender.

    Args:
        gender: "masculine", "feminine", or None for all voices

    Returns:
        Dictionary of voice models matching the criteria
    """
    if gender:
        return {k: v for k, v in VOICE_DATABASE.items() if v["gender"] == gender}
    return VOICE_DATABASE

def list_available_voices():
    """
    List all available Deepgram Aura voices with their characteristics.
    """
    print("\n" + "="*80)
    print("🎤 AVAILABLE DEEPGRAM AURA VOICES")
    print("="*80)

    # Group by gender
    masculine_voices = get_available_voices_by_gender("masculine")
    feminine_voices = get_available_voices_by_gender("feminine")

    print(f"\n👨 MASCULINE VOICES ({len(masculine_voices)}):")
    for voice_id, voice_info in masculine_voices.items():
        print(f"   • {voice_id}")
        print(f"     Age: {voice_info['age_group']} | Accent: {voice_info['accent']}")
        print(f"     Characteristics: {', '.join(voice_info['characteristics'])}")
        print(f"     Use Cases: {', '.join(voice_info['use_cases'])}")
        print()

    print(f"\n👩 FEMININE VOICES ({len(feminine_voices)}):")
    for voice_id, voice_info in feminine_voices.items():
        print(f"   • {voice_id}")
        print(f"     Age: {voice_info['age_group']} | Accent: {voice_info['accent']}")
        print(f"     Characteristics: {', '.join(voice_info['characteristics'])}")
        print(f"     Use Cases: {', '.join(voice_info['use_cases'])}")
        print()

    print("="*80)

def extract_partial_script(response_text):
    """
    Extract partial script from malformed JSON response.
    This is a fallback when the JSON is incomplete or malformed.
    """
    try:
        # Find all complete JSON objects using regex
        import re

        # Pattern to match complete JSON objects
        pattern = r'\{\s*"character"\s*:\s*"([^"]+)"\s*,\s*"line"\s*:\s*"([^"]+)"\s*\}'
        matches = re.findall(pattern, response_text)

        if matches:
            script = []
            for character, line in matches:
                script.append({
                    "character": character,
                    "line": line
                })
            return script

        # Alternative: try to find objects with escaped quotes
        pattern2 = r'\{\s*"character"\s*:\s*"([^"]+)"\s*,\s*"line"\s*:\s*"([^"]*(?:\\.[^"]*)*)"\s*\}'
        matches2 = re.findall(pattern2, response_text)

        if matches2:
            script = []
            for character, line in matches2:
                # Unescape the line
                line = line.replace('\\"', '"').replace('\\n', '\n').replace('\\t', '\t')
                script.append({
                    "character": character,
                    "line": line
                })
            return script

        return []

    except Exception as e:
        print(f"Error in extract_partial_script: {e}")
        return []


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
    Convert a random story text into a drama script format using Google Gemini with enhanced emotional cues.

    Args:
        story_text (str): The input story text to convert

    Returns:
        List[Dict[str, str]]: A list of dictionaries with 'character' and 'line' keys,
                             similar to the DRAMA_SCRIPT format with emotional cues
    """
    try:
        # Configure Google Generative AI
        genai.configure(api_key=GOOGLE_API_KEY)

        # Use Gemini 2.0 Flash for better emotional understanding and script generation
        model = genai.GenerativeModel('gemini-2.0-flash-001')

        # Create an enhanced prompt for the LLM with detailed emotional guidance
        prompt = f"""
You are a professional scriptwriter and voice acting director specializing in converting stories into dramatic scripts for audio production with rich emotional expression.

Convert the following story text into a drama script format. The script should:

1. Break the story into dialogue and narration
2. Assign characters appropriate names (avoid generic names like "Person A")
3. Include a NARRATOR for descriptive passages
4. Add detailed emotional cues in parentheses for EVERY dialogue line to guide voice actors
5. Use specific emotional descriptors that voice models can interpret
6. Keep dialogue natural and engaging
7. Ensure the script flows well for audio production

EMOTIONAL CUES GUIDELINES:
- Use specific emotions like: (excited), (worried), (angry), (sad), (happy), (scared), (confident), (nervous), (bored), (frustrated), (surprised), (whispering), (yelling), (calm), (urgent), (mysterious), (playful), (serious), (gentle), (firm)
- Combine emotions when appropriate: (excited and nervous), (sad and tired), (angry and frustrated)
- Add intensity levels: (very excited), (slightly worried), (extremely angry)
- Include speaking styles: (whispering), (yelling), (mumbling), (cheerfully), (gloomily), (enthusiastically)

Story to convert:
{story_text}

IMPORTANT: Return ONLY a valid JSON array. Do not include any text before or after the JSON.
Each object must have exactly two fields: "character" and "line".
Escape any quotes in the dialogue using backslashes.

Example format with rich emotional cues:
[
    {{"character": "NARRATOR", "line": "Once upon a time, in a small village..."}},
    {{"character": "ALICE", "line": "(excited and nervous) I can\\'t believe we\\'re finally here!"}},
    {{"character": "BOB", "line": "(confidently) Me neither. This place is amazing."}},
    {{"character": "ALICE", "line": "(worried and whispering) But I\\'m scared of the dark."}},
    {{"character": "CAPTAIN", "line": "(calm and reassuring) Don\\'t worry, I\\'ll protect you both."}}
]

Return the complete JSON array without any additional text or formatting.
"""

        # Call Gemini API with optimized settings for emotional script generation
        response = model.generate_content(
            prompt,
            generation_config=genai.types.GenerationConfig(
                temperature=0.8,  # Higher creativity for emotional variety
                max_output_tokens=6000,  # Increased for detailed emotional scripts
                top_p=0.9,  # Better diversity in emotional expressions
                top_k=40,  # Balanced creativity and coherence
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

            # Clean up the response text
            response_text = response_text.strip()

            # Try to fix common JSON issues
            if not response_text.startswith('['):
                # Find the first '[' if it exists
                start_idx = response_text.find('[')
                if start_idx != -1:
                    response_text = response_text[start_idx:]
                else:
                    raise ValueError("No JSON array found in response")

            # Try to fix incomplete JSON by finding the last complete object
            if not response_text.endswith(']'):
                # Find the last complete object
                last_complete_idx = response_text.rfind('}')
                if last_complete_idx != -1:
                    # Find the start of the last complete object
                    last_obj_start = response_text.rfind('{', 0, last_complete_idx)
                    if last_obj_start != -1:
                        # Extract up to the last complete object
                        response_text = response_text[:last_complete_idx + 1] + ']'
                    else:
                        raise ValueError("No complete JSON objects found")
                else:
                    raise ValueError("No complete JSON objects found")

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
            print(f"Raw response length: {len(response_text)} characters")
            print(f"Raw response preview: {response_text[:500]}...")

            # Try to extract partial script from malformed JSON
            try:
                print("🔄 Attempting to extract partial script...")
                partial_script = extract_partial_script(response_text)
                if partial_script:
                    print(f"✅ Extracted partial script with {len(partial_script)} lines")
                    return partial_script
            except Exception as extract_error:
                print(f"❌ Failed to extract partial script: {extract_error}")

            return []
        except ValueError as e:
            print(f"❌ Invalid response format: {e}")
            print(f"Raw response preview: {response_text[:500]}...")
            return []

    except Exception as e:
        print(f"❌ Error converting story to drama script: {e}")
        return []

# --- MAIN ORCHESTRATION LOGIC ---

def generate_story_images(story_text: str, max_images: int = 5) -> List[Dict[str, str]]:
    """
    Generate images for a story using AI.

    Args:
        story_text: The story text to generate images for
        max_images: Maximum number of images to generate

    Returns:
        List of dictionaries containing scene data and image paths
    """
    try:
        print(f"🎨 Starting image generation for story...")
        generator = StoryImageGenerator()
        images = generator.generate_story_images(story_text, max_images)

        if images:
            print(f"✅ Successfully generated {len(images)} story images")
            return images
        else:
            print("❌ No images were generated")
            return []

    except Exception as e:
        print(f"❌ Error generating story images: {e}")
        return []


def build_audio_drama(story_text: str = None, drama_script: List[Dict[str, str]] = None):
    """
    Build an audio drama from either a story text or a pre-existing drama script.

    Args:
        story_text (str, optional): The story text to convert to drama script
        drama_script (List[Dict[str, str]], optional): Pre-existing drama script

    Returns:
        bool: True if successful, False otherwise
    """
    try:
        # Determine which script to use
        if story_text:
            print("🎭 Converting story to drama script...")
            script_to_use = convert_story_to_drama_script(story_text)
            if not script_to_use:
                print("❌ Failed to convert story to drama script")
                return False
            print(f"✅ Successfully converted story to {len(script_to_use)} script lines")
        elif drama_script:
            print("📝 Using provided drama script...")
            script_to_use = drama_script
        else:
            print("📝 Using default DRAMA_SCRIPT...")
            script_to_use = DRAMA_SCRIPT

        if not script_to_use:
            print("❌ No script available for audio generation")
            return False

        # --- STEP 1: Identify Characters and Create Voice Map ---
        print("\n🔍 Analyzing characters in the script...")
        characters = identify_characters(script_to_use)

        print(f"\n📊 Found {len(characters)} unique characters:")
        for char_name, char_data in characters.items():
            print(f"   • {char_name}: {char_data['line_count']} lines")

        print("\n🎭 Creating intelligent voice mapping...")
        global VOICE_MAP
        VOICE_MAP = create_intelligent_voice_map(characters)

        # Display comprehensive voice mapping summary
        display_voice_mapping_summary(characters, VOICE_MAP)

        # Initialize the Deepgram Client with API key
        deepgram = DeepgramClient(api_key=DEEPGRAM_API_KEY)

        # Create a directory to store individual audio segments
        if not os.path.exists(OUTPUT_DIR):
            os.makedirs(OUTPUT_DIR)

        print(f"\n🎵 Starting audio generation for {len(script_to_use)} lines...")
        segment_files = [] # To store the paths of generated files

        # --- STEP 1: Generate Audio (Line by Line) ---
        for i, entry in enumerate(script_to_use):
            character = entry["character"]
            line = entry["line"]

            # Get the voice for this character
            voice_model = VOICE_MAP.get(character)
            if not voice_model:
                print(f"Warning: No voice found for character '{character}'. Using default.")
                voice_model = "aura-asteria-en" # Default to narrator

            # Clean the text and extract emotional cues for SSML processing
            cleaned_text, ssml_params = clean_text(line, preserve_emotions=True)
            
            # Create SSML formatted text with emotional parameters
            text_to_speak = create_ssml_text(cleaned_text, ssml_params)
            
            # Log the emotional processing for debugging
            if ssml_params:
                print(f"   Emotional SSML: {ssml_params}")
                print(f"   SSML Text: {text_to_speak}")

            # Skip empty lines (e.g., if a line was *only* an action)
            if not text_to_speak:
                continue

            print(f"Generating line {i}: {character} ({voice_model})...")

            # Define the output filename for this segment
            filename = os.path.join(OUTPUT_DIR, f"line_{i:04d}.wav")
            segment_files.append(filename)

            try:
                # Call the Deepgram API with SSML support
                # Check if text contains SSML tags
                if '<speak>' in text_to_speak:
                    # Use SSML for emotional processing
                    audio_iterator = deepgram.speak.v1.audio.generate(
                        ssml=text_to_speak,
                        model=voice_model,
                        encoding="linear16",
                        container="wav"
                    )
                else:
                    # Use regular text for non-emotional lines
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
                print(f"📁 Individual segments saved in '{OUTPUT_DIR}' directory")
                return True
            else:
                print("❌ Failed to combine audio files")
                print("You can manually combine them using ffmpeg:")
                print(f"ffmpeg -i \"concat:{'|'.join(segment_files)}\" -acodec copy {FINAL_FILE}")
                return False
        else:
            print("❌ No audio files were generated successfully")
            return False

    except Exception as e:
        print(f"❌ An error occurred during audio generation: {e}")
        return False

def demo_story_to_audio():
    """
    Demonstration function showing how to convert a story to audio drama.
    """
    # Example story text
    # sample_story = """
    # Sarah was walking through the forest when she heard a strange noise behind her.
    # She turned around quickly, but there was nothing there. The wind rustled the leaves
    # above her head. "Hello?" she called out nervously. A voice replied from somewhere
    # in the trees: "Don't be afraid, Sarah. I've been waiting for you." Sarah's heart
    # raced as she realized she wasn't alone in the forest.
    # """

    sample_story = """
    A simple game of hide-and-seek leads the children into the adventure of their lives. An exciting story that will have little readers turning the pages, eager to know what comes next.

James, his sister Sally, and Mark, their BFF (Best Friend Forever) were bored. They had played all day but now that it was dark and difficult to see, they had nothing to do. They couldn’t play soccer because they couldn’t see the ball. They didn’t want to go inside and play a game because it was a beautiful springtime night and they liked being outside, especially after having to play inside all winter long. They just didn’t know what to do and it was a little too early for them to go home. “I guess I’ll just go home,” Mark said in a sad voice. “Aww come on,” replied James. “We still have time for another game of – of something.” Then Sally said, “I have an idea! Let’s play Hide-and Seek.”

“I was just going to say that,” James said. “Yah, I’ll bet,” replied his sister. “You always say you were thinking of whatever I think of,” she snapped. “Do not!” James said in a loud voice. “Do too,” yelled Sally. Mark just looked down at the ground and shook his head from side to side. “They are at it again,” he mumbled to himself. Then he yelled, “Okay, let’s play Hide-and-Seek I’ll be the seeker!” He turned, faced a big tree, closed his eyes, and started counting out loud. “100 – 99 – 98 – 97 …..” Sally and Mark stopped arguing, looked at each other, and ran off in different directions to find a hiding place. In the distance they could still hear Mark counting “4 – 3 – 2 – 1. Ready or not, here I come!” Then he turned and began looking for places where they could be hiding.

Finding Sally was easy. She always ran off and then circled back so she would be close to “base,” the safe place to get to before being tagged. Mark looked for the biggest tree and ran towards it. But she wasn’t there. “I’ll bet she’s behind that big bush,” he said to himself. So he ran to it and was ready to tag her, but she wasn’t there either.

As he turned around, he saw James running towards “base” and darted after him. Just before he touched James’ shoulder, James tagged the “base” and yelled out “SAFE!” “Did you get Sally yet?” James asked. “No,” said Mark. “I haven’t been able to find her and it’s getting late and we need to be heading home.”

So both boys yelled out “Come on out Sally, it’s late.” But there was no reply. Not even a little snicker from somewhere in the darkness. They yelled again. “Come on out Sally, it’s late.” Still there was no reply from Sally. They began to worry and started searching for her. As they walked around the area they called out “Sally, come on, we give up; you’re safe.” But no matter where they looked, or how much they called out, Sally didn’t answer. It was as if she disappeared.

Sally was wondering what had happened. All she could remember was crawling under the big trunk of a fallen tree to hide. Now, as she looked up, she saw several stars through a small hole above her head. She had fallen into a hole when she crawled under the tree trunk. “Help!” she yelled and heard her voice echo throughout what must have been a cave. “HELP! Help, help, help!”

“Did you hear that, James?” Mark said excitedly. “Sally just yelled for help.” “Keep yelling Sally,” James screamed. “That way we can find you.” Sally heard her brother and kept screaming. After a short while the boys were standing next to the big tree trunk. “Hey! Are you stuck under this tree?” asked James. “Kind of,” Sally yelled. “When I crawled under it to hide, I fell into a cave. Please help me, I’m scared. It’s dark and I can’t get out.”

Mark said, “James you stay with Sally and I will go get my dad.” Then he dashed off into the darkness. “Don’t be scared,” James said. “I am right here with you.” “No, you’re not,” Sally sobbed. “You’re up there and I’m down here.” As Sally turned in the darkness of the cave, she bumped into something, screamed, and began to cry.

“What’s wrong?” James yelled. “There’s something down here with me,” Sally replied in a shaky voice. Just then, Mark and his dad came running through the woods. Mark’s father knelt down and asked Sally if she was okay. He could hear her crying and sobbing. “Sally, are you hurt?” he asked. “No,” she said. “But I’m scared and there is something down here with me.” “Stand back Sally. I am lowering a rope and will be down with you in a second.”

Mark’s dad tied the rope to the tree, found the hole under the tree trunk, wiggled a bit, and lowered himself into the cave. Sally could see him coming down the rope and stopped crying. Not only was he there but the cave became brighter from the beam of his flashlight as it danced across the cave’s floor and walls.

As he reached the floor of the cave, he shone the light on Sally and gave her a big hug. “Don’t be frightened,” he said. “I’ll have you out of here in no time.” Then he shone the light around and saw that she had fallen into a small cave. And very close to her, in the middle of the cave, was something wrapped in layers of old blankets.

“Mark, James, there’s something down here. I am going to tie it to the rope and I want you to pull it out.” “Okay,” they replied. The boys pulled out the object, untied it, and let the loose end of the rope fall back into the cave. The cave wasn’t deep and Marks’ dad boosted Sally over his head so she could crawl out. He then grabbed the rope and with a little jump, was able to grab the opening and pull himself out.

“Let’s go back to my house for a cup of hot tea. I’ll call your parents so they aren’t worried, and we’ll see what treasure Sally found.” He said.

When they got to Mark’s house, they sipped their tea and began unwrapping the treasure. They carefully peeled off layers of old blankets and cloth to reveal a wooden box. They slowly opened it and stared in amazement.

“Oh my,” Sally said in disbelief. “I don’t believe what I am seeing.” The boys and Mark’s father just stared. Inside the box were jewels of every color you could imagine. There were diamonds, rubies, sapphires, and emeralds of all shapes and sizes. Intermixed they could see several gold coins and strands of pearls. “We’re rich,” the boys screamed. “Not quite,” interrupted Mark’s father. “Someone could have lost this and I don’t think you should plan on spending any of it until we find out a little more. Besides, Sally found it.” “I’ll share it,” Sally said happily. “That’s nice Sally,” replied Marks dad. But the right thing to do is contact the authorities.”

The next day, the four of them and Sally’s mother drove to the police station, explained what had happened, and gave the treasure to the police to hold while they conducted their investigation. They left the police station sadly and even the double dipped ice cream cones Mark’s father bought for them didn’t make them smile. They drove back in silence.

Several weeks passed with no word from the police. Then, one evening, Mark’s father called James, Sally, and their parents. “The police just called and I think you should come over right now,” he said. “I’m afraid there is some bad news about the treasure. The police are on their way and will explain everything when you get here.”

Sally and James didn’t say much during the ride to Mark’s house. Sally thought that since it was “bad news” the treasure belonged to someone else, even though they probably lost it. “Whatever happened to ‘finders-keepers’?” she mumbled. “What did you say Sally?” her mother asked. “Oh, nothing.” Sally replied. Then she let out a long, sad sigh that echoed through the car.

When they arrived at Mark’s house, the police were there with the treasure box. As Sally entered, the captain introduced himself and said, “Sally, this is yours. Your parents need to sign some papers but the box and its contents are yours.”

Sally, Mark, and James shrieked with joy and danced around the room. Then Sally said, “What is the bad news?” The captain smiled and said. “The treasure is worth more money than you can imagine and with your new found wealth comes great responsibility.” Sally didn’t quite understand what the captain was talking about and right now it really didn’t matter.

Mark asked, “Are you going to share?” “Of course,” Sally said. “If you and James didn’t help me I might still be there.” Several days later Sally asked everyone over to her house. “I have decided what to do with the money from the treasure after it is sold,” she said. “I am giving 1/6 to our Mom and Dad, 1/6 to Mark’s Mom and Dad, 1/6 to Mark, 1/6 to James, and 1/6 for me.” “There is an extra 1/6,” Mark proudly stated. He loved math and was right on top of Sally’s calculations.

“No there’s not,” Sally said. “Is too,” James said. “Is not,” Sally said in an angered voice. Just as Mark was going to say, “They are at it again,” Sally said, “This is why there isn’t an extra 1/6! I am giving it to the local charity, so it can be given to those less fortunate and in need.” Her mother and father said it was a caring and responsible thing to do. They were very proud of her and knew that she understood what the captain meant when he had turned the treasure over to her just days before.

Let me know if you want any further formatting or a summary!

    """

    print("🎭 StoryTeller Demo: Story to Audio Drama")
    print("=" * 60)
    print(f"📖 Original Story:\n{sample_story.strip()}\n")

    # Convert story to audio drama
    success = build_audio_drama(story_text=sample_story)

    if success:
        print("\n🎉 Demo completed successfully!")
        print(f"📁 Check '{FINAL_FILE}' for the final audio drama")
        print(f"📁 Check '{OUTPUT_DIR}' for individual audio segments")
    else:
        print("\n❌ Demo failed. Please check the error messages above.")

    return success

def demo_script_to_audio():
    """
    Demonstration function showing how to convert a pre-existing script to audio drama.
    """
    print("🎭 StoryTeller Demo: Script to Audio Drama")
    print("=" * 60)

    # Use the default DRAMA_SCRIPT
    success = build_audio_drama(drama_script=DRAMA_SCRIPT)

    if success:
        print("\n🎉 Demo completed successfully!")
        print(f"📁 Check '{FINAL_FILE}' for the final audio drama")
        print(f"📁 Check '{OUTPUT_DIR}' for individual audio segments")
    else:
        print("\n❌ Demo failed. Please check the error messages above.")

    return success

def demo_emotional_script_generation():
    """
    Demonstration function showing enhanced emotional script generation.
    """
    # Example story text with emotional content
    emotional_story = """
    Sarah was walking through the dark forest when she heard a strange noise behind her.
    She turned around quickly, but there was nothing there. The wind rustled the leaves
    above her head. "Hello?" she called out nervously. A voice replied from somewhere
    in the trees: "Don't be afraid, Sarah. I've been waiting for you." Sarah's heart
    raced as she realized she wasn't alone in the forest. She started to run, but
    the voice called out again: "Please, don't run away. I need your help." Sarah
    stopped and turned around, her curiosity overcoming her fear.
    """

    print("🎭 StoryTeller Demo: Enhanced Emotional Script Generation")
    print("=" * 70)
    print(f"📖 Original Story:\n{emotional_story.strip()}\n")

    # Convert story to emotional drama script
    print("🎬 Converting story to emotional drama script...")
    emotional_script = convert_story_to_drama_script(emotional_story)

    if emotional_script:
        print(f"\n✅ Successfully generated emotional script with {len(emotional_script)} lines")
        print("\n📝 Generated Script Preview:")
        print("-" * 50)

        for i, entry in enumerate(emotional_script[:8]):  # Show first 8 lines
            character = entry["character"]
            line = entry["line"]
            print(f"{i+1:2d}. {character}: {line}")

        if len(emotional_script) > 8:
            print(f"... and {len(emotional_script) - 8} more lines")

        print("\n🎵 Generating audio with emotional voices...")
        success = build_audio_drama(drama_script=emotional_script)

        if success:
            print("\n🎉 Emotional audio drama generated successfully!")
            print(f"📁 Check '{FINAL_FILE}' for the final audio drama")
            print(f"📁 Check '{OUTPUT_DIR}' for individual audio segments")
        else:
            print("\n❌ Failed to generate emotional audio drama")
    else:
        print("\n❌ Failed to generate emotional script")

    return emotional_script

# --- RUN THE ORCHESTRATOR ---
if __name__ == "__main__":
    print("🎭 StoryTeller - AI Audio Drama Generator")
    print("=" * 60)
    print("Choose an option:")
    print("1. Convert story text to audio drama (using Gemini)")
    print("2. Convert existing script to audio drama")
    print("3. Use default DRAMA_SCRIPT")
    print("4. List available Deepgram Aura voices")
    print("5. Demo enhanced emotional script generation")
    print()

    try:
        choice = input("Enter your choice (1-5): ").strip()

        if choice == "1":
            # Demo: Story to Audio Drama
            demo_story_to_audio()
        elif choice == "2":
            # Demo: Script to Audio Drama
            demo_script_to_audio()
        elif choice == "3":
            # Use default script
            print("📝 Using default DRAMA_SCRIPT...")
            success = build_audio_drama()
            if success:
                print(f"\n🎉 Audio drama generated successfully!")
                print(f"📁 Check '{FINAL_FILE}' for the final audio drama")
            else:
                print("\n❌ Failed to generate audio drama")
        elif choice == "4":
            # List available voices
            list_available_voices()
        elif choice == "5":
            # Demo enhanced emotional script generation
            demo_emotional_script_generation()
        else:
            print("❌ Invalid choice. Using default DRAMA_SCRIPT...")
            build_audio_drama()

    except KeyboardInterrupt:
        print("\n\n👋 Goodbye!")
    except Exception as e:
        print(f"\n❌ Error: {e}")
        print("Falling back to default DRAMA_SCRIPT...")
        build_audio_drama()
