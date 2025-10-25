#!/usr/bin/env python3
"""
Image Generator Module for StoryTeller
Generates story-matching images using Hailou AI (MiniMax) for visual storytelling with scene coherence.
"""

import os
import json
import base64
import requests
from typing import List, Dict, Optional, Tuple, Any
from pathlib import Path
import google.generativeai as genai
from google import genai as google_genai
from google.genai import types
from PIL import Image
from io import BytesIO
from dotenv import load_dotenv
from openai import OpenAI

# Load environment variables
load_dotenv()

# Configuration
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
MINIMAX_API_KEY = os.getenv("MINIMAX_API_KEY")
IMAGES_DIR = Path("story_images")
IMAGES_DIR.mkdir(exist_ok=True)

# Hailou AI (MiniMax) Configuration
HAILOU_API_BASE_URL = "https://api.minimax.io/v1"
HAILOU_IMAGE_GENERATION_URL = f"{HAILOU_API_BASE_URL}/image_generation"

class StoryImageGenerator:
    """Generates images for story segments using Hailou AI (MiniMax) with scene coherence."""

    def __init__(self):
        """Initialize the image generator."""
        if not MINIMAX_API_KEY:
            raise ValueError("MINIMAX_API_KEY environment variable is required.")

        if not GOOGLE_API_KEY:
            raise ValueError("GOOGLE_API_KEY environment variable is required for story analysis.")

        # Configure Gemini for text generation (using old library)
        genai.configure(api_key=GOOGLE_API_KEY)
        self.text_model = genai.GenerativeModel('gemini-2.0-flash-exp')

        # Configure Hailou AI (MiniMax) for image generation
        self.hailou_api_key = MINIMAX_API_KEY
        self.hailou_headers = {
            "Authorization": f"Bearer {self.hailou_api_key}",
            "Content-Type": "application/json"
        }

        # Configure OpenAI DALL-E as fallback
        if OPENAI_API_KEY:
            self.openai_client = OpenAI(api_key=OPENAI_API_KEY)
        else:
            self.openai_client = None

        self.story_context = {}  # Store story context for continuity
        self.character_references = {}  # Store character reference images for consistency

    def analyze_story_for_images(self, story_text: str, max_images: int = 5) -> List[Dict[str, str]]:
        """
        Analyze story and identify key scenes for image generation.
        Each scene will have both beginning and end images for better storytelling.

        Args:
            story_text: The complete story text
            max_images: Maximum number of scenes (each scene gets 2 images: beginning and end)

        Returns:
            List of dictionaries with scene descriptions and prompts
        """
        try:
            # First, extract story themes and character descriptions
            story_analysis = self._analyze_story_themes(story_text)

            prompt = f"""
            Analyze this story and identify the {max_images} most important visual scenes for image generation.
            Each scene will have TWO images: a beginning image and an end image to show progression.

            Story: {story_text}

            Story Analysis:
            - Genre: {story_analysis.get('genre', 'unknown')}
            - Setting: {story_analysis.get('setting', 'unknown')}
            - Main Characters: {', '.join(story_analysis.get('characters', []))}
            - Visual Style: {story_analysis.get('visual_style', 'realistic')}
            - Mood: {story_analysis.get('mood', 'neutral')}

            For each scene, provide:
            1. A brief scene description (1-2 sentences)
            2. Beginning image prompt (how the scene starts)
            3. End image prompt (how the scene concludes or transforms)
            4. The approximate timing in the story (beginning, middle, end)
            5. Character descriptions for consistency across both images
            6. Visual style elements to maintain coherence
            7. Key visual elements that should appear in both images

            Return ONLY a valid JSON array with this structure:
            [
                {{
                    "scene_number": 1,
                    "scene_description": "Brief description of the scene",
                    "beginning_prompt": "Detailed prompt for the beginning of the scene with visual details, character descriptions, setting, lighting, composition, and style",
                    "end_prompt": "Detailed prompt for the end/conclusion of the scene showing transformation or resolution",
                    "timing": "beginning/middle/end",
                    "key_elements": ["element1", "element2", "element3"],
                    "character_descriptions": {{"character_name": "detailed visual description with specific features for consistency"}},
                    "visual_style": "specific style elements for consistency",
                    "mood": "emotional tone of the scene",
                    "scene_progression": "description of how the scene transforms from beginning to end"
                }}
            ]

            Focus on scenes with:
            - Strong visual elements (settings, characters, actions)
            - Emotional moments with clear progression
            - Key plot points that show transformation
            - Atmospheric scenes with beginning and end states

            IMPORTANT: Return ONLY valid JSON. No additional text.
            """

            response = self.text_model.generate_content(
                prompt,
                generation_config=genai.types.GenerationConfig(
                    temperature=0.7,
                    max_output_tokens=2000,
                )
            )

            response_text = response.text.strip()

            # Parse JSON response
            try:
                # Clean up response text (remove markdown formatting)
                response_text = response_text.strip()
                if response_text.startswith('```json'):
                    response_text = response_text[7:]  # Remove ```json
                if response_text.endswith('```'):
                    response_text = response_text[:-3]  # Remove ```
                response_text = response_text.strip()

                scenes = json.loads(response_text)
                print(f"✅ Successfully analyzed story for {len(scenes)} image scenes")
                return scenes
            except json.JSONDecodeError as e:
                print(f"❌ Failed to parse JSON response: {e}")
                print(f"Raw response: {response_text[:200]}...")
                return []

        except Exception as e:
            print(f"❌ Error analyzing story for images: {e}")
            return []

    def _analyze_story_themes(self, story_text: str) -> Dict[str, Any]:
        """
        Analyze story to extract themes, genre, and visual elements for consistent image generation.
        """
        try:
            prompt = f"""
            Analyze this story and extract key visual and thematic elements for consistent image generation:

            Story: {story_text}

            Return ONLY a valid JSON object with this structure:
            {{
                "genre": "fantasy/sci-fi/mystery/adventure/horror/romance/etc",
                "setting": "detailed description of the main setting",
                "characters": ["character1", "character2", "character3"],
                "visual_style": "realistic/cartoon/anime/painting/digital art/etc",
                "mood": "dark/bright/mysterious/cheerful/melancholic/etc",
                "color_palette": "warm/cool/monochrome/vibrant/etc",
                "time_period": "medieval/modern/futuristic/victorian/etc",
                "key_themes": ["theme1", "theme2", "theme3"]
            }}

            IMPORTANT: Return ONLY valid JSON. No additional text.
            """

            response = self.text_model.generate_content(
                prompt,
                generation_config=genai.types.GenerationConfig(
                    temperature=0.3,
                    max_output_tokens=1000,
                )
            )

            response_text = response.text.strip()

            # Clean up response text (remove markdown formatting)
            if response_text.startswith('```json'):
                response_text = response_text[7:]
            if response_text.endswith('```'):
                response_text = response_text[:-3]
            response_text = response_text.strip()

            analysis = json.loads(response_text)
            self.story_context = analysis  # Store for continuity
            return analysis

        except Exception as e:
            print(f"❌ Error analyzing story themes: {e}")
            return {
                "genre": "unknown",
                "setting": "unknown",
                "characters": [],
                "visual_style": "realistic",
                "mood": "neutral",
                "color_palette": "neutral",
                "time_period": "modern",
                "key_themes": []
            }

    def generate_image_with_hailou(self, prompt: str, scene_data: Dict[str, str], scene_index: int, image_type: str = "beginning") -> Optional[str]:
        """
        Generate an image using Hailou AI (MiniMax) API.

        Args:
            prompt: The image generation prompt
            scene_data: Scene information
            scene_index: Scene index
            image_type: "beginning" or "end" to indicate which image of the scene

        Returns:
            Path to generated image file or None if failed
        """
        try:
            print(f"🎨 Generating {image_type} image with Hailou AI for scene {scene_index + 1}")

            # Prepare the request payload for Hailou AI
            payload = {
                "model": "image-01",
                "prompt": prompt,
                "aspect_ratio": "16:9",
                "response_format": "url",
                "n": 1,
                "prompt_optimizer": True
            }

            # Add seed for consistency if we have character references
            if scene_index in self.character_references:
                payload["seed"] = scene_index * 1000  # Use scene index as base seed

            response = requests.post(
                HAILOU_IMAGE_GENERATION_URL,
                headers=self.hailou_headers,
                json=payload,
                timeout=60
            )

            response.raise_for_status()
            result = response.json()

            if result.get("base_resp", {}).get("status_code") == 0:
                image_urls = result.get("data", {}).get("image_urls", [])
                if image_urls:
                    # Download the image
                    image_url = image_urls[0]
                    image_response = requests.get(image_url, timeout=30)
                    image_response.raise_for_status()

                    # Save the image
                    image_filename = f"scene_{scene_index + 1:02d}_{image_type}_{scene_data['timing']}.png"
                    image_path = IMAGES_DIR / image_filename

                    with open(image_path, 'wb') as f:
                        f.write(image_response.content)

                    print(f"✅ Successfully generated Hailou AI {image_type} image: {image_path}")
                    return str(image_path)
                else:
                    print(f"❌ No image URLs in Hailou AI response")
                    return None
            else:
                error_msg = result.get("base_resp", {}).get("status_msg", "Unknown error")
                print(f"❌ Hailou AI API error: {error_msg}")
                return None

        except requests.exceptions.RequestException as e:
            print(f"❌ Hailou AI request failed: {e}")
            return None
        except Exception as e:
            print(f"❌ Hailou AI image generation failed: {e}")
            return None

    def generate_image_for_scene(self, scene_data: Dict[str, str], scene_index: int) -> Dict[str, Optional[str]]:
        """
        Generate both beginning and end images for a specific scene using Hailou AI.

        Args:
            scene_data: Dictionary containing scene information
            scene_index: Index of the scene for filename

        Returns:
            Dictionary with 'beginning' and 'end' image paths
        """
        try:
            # Build comprehensive prompts with story context and continuity
            story_context = self.story_context
            character_descriptions = scene_data.get('character_descriptions', {})
            visual_style = scene_data.get('visual_style', story_context.get('visual_style', 'realistic'))
            mood = scene_data.get('mood', story_context.get('mood', 'neutral'))

            # Create continuity context from previous scenes
            continuity_context = self._build_continuity_context(scene_index)

            # Generate LLM-powered prompts for both images
            beginning_prompt = self._generate_llm_prompt(
                scene_data,
                story_context,
                character_descriptions,
                "beginning"
            )

            end_prompt = self._generate_llm_prompt(
                scene_data,
                story_context,
                character_descriptions,
                "end"
            )

            print(f"🎨 Generating images for scene {scene_index + 1}: {scene_data['scene_description']}")

            # Check if we have character references for consistency
            character_ref_url = None
            if character_descriptions:
                # Use the first character's reference if available
                first_char = list(character_descriptions.keys())[0]
                character_ref_url = self.character_references.get(first_char)

            # Generate beginning image
            if character_ref_url:
                beginning_image_path = self.generate_image_with_character_reference(
                    beginning_prompt, scene_data, scene_index, "beginning", character_ref_url
                )
            else:
                beginning_image_path = self.generate_image_with_hailou(
                    beginning_prompt, scene_data, scene_index, "beginning"
                )

            # Generate end image
            if character_ref_url:
                end_image_path = self.generate_image_with_character_reference(
                    end_prompt, scene_data, scene_index, "end", character_ref_url
                )
            else:
                end_image_path = self.generate_image_with_hailou(
                    end_prompt, scene_data, scene_index, "end"
                )

            # If Hailou AI fails, try fallback methods
            if not beginning_image_path and self.openai_client:
                print("🔄 Trying DALL-E for beginning image...")
                beginning_image_path = self._generate_image_with_dalle(
                    beginning_prompt, scene_data, scene_index, "beginning"
                )

            if not end_image_path and self.openai_client:
                print("🔄 Trying DALL-E for end image...")
                end_image_path = self._generate_image_with_dalle(
                    end_prompt, scene_data, scene_index, "end"
                )

            # Create placeholder images if all methods fail
            if not beginning_image_path:
                print("⚠️ Creating placeholder for beginning image")
                beginning_image_path = self._create_enhanced_placeholder_image(
                    scene_data, scene_index, "beginning"
                )

            if not end_image_path:
                print("⚠️ Creating placeholder for end image")
                end_image_path = self._create_enhanced_placeholder_image(
                    scene_data, scene_index, "end"
                )

            return {
                "beginning": beginning_image_path,
                "end": end_image_path
            }

        except Exception as e:
            print(f"❌ Error generating images for scene {scene_index + 1}: {e}")
            return {
                "beginning": self._create_enhanced_placeholder_image(scene_data, scene_index, "beginning"),
                "end": self._create_enhanced_placeholder_image(scene_data, scene_index, "end")
            }

    def _generate_llm_prompt(self, scene_data: Dict[str, str], story_context: Dict[str, Any],
                            character_descriptions: Dict[str, str], image_type: str) -> str:
        """
        Use LLM to generate a descriptive, visual prompt for Hailou AI image generation.

        Args:
            scene_data: Scene information
            story_context: Story context for consistency
            character_descriptions: Character descriptions for consistency
            image_type: "beginning" or "end"

        Returns:
            LLM-generated descriptive prompt for Hailou AI
        """
        try:
            print(f"🤖 Generating LLM prompt for {image_type} image...")

            # Create a comprehensive prompt for the LLM to generate image prompts
            llm_prompt = f"""
            You are an expert image prompt engineer for AI image generation. Create a detailed, visual prompt for Hailou AI to generate a high-quality scene image.

            SCENE INFORMATION:
            - Scene Description: {scene_data['scene_description']}
            - Image Type: {image_type} (beginning or end of the scene)
            - Timing: {scene_data['timing']}
            - Key Elements: {', '.join(scene_data.get('key_elements', []))}

            STORY CONTEXT:
            - Genre: {story_context.get('genre', 'fantasy')}
            - Setting: {story_context.get('setting', 'enchanted forest')}
            - Visual Style: {scene_data.get('visual_style', story_context.get('visual_style', 'realistic'))}
            - Mood: {scene_data.get('mood', story_context.get('mood', 'neutral'))}
            - Color Palette: {story_context.get('color_palette', 'vibrant')}
            - Time Period: {story_context.get('time_period', 'medieval')}

            CHARACTER DESCRIPTIONS:
            {self._format_character_descriptions(character_descriptions)}

            REQUIREMENTS:
            1. Create a vivid, descriptive prompt that will generate an actual visual scene (not text)
            2. Include specific visual details: lighting, composition, colors, textures, atmosphere
            3. Describe characters, settings, and objects in detail
            4. Specify art style and quality requirements
            5. Keep the prompt under 1400 characters for Hailou AI
            6. Focus on visual elements that create a compelling scene
            7. Make it cinematic and engaging

            Generate ONLY the image prompt text. No explanations or additional text.
            """

            response = self.text_model.generate_content(
                llm_prompt,
                generation_config=genai.types.GenerationConfig(
                    temperature=0.8,
                    max_output_tokens=800,
                )
            )

            generated_prompt = response.text.strip()

            # Clean up the response
            if generated_prompt.startswith('```'):
                lines = generated_prompt.split('\n')
                generated_prompt = '\n'.join(lines[1:-1]) if len(lines) > 2 else generated_prompt

            generated_prompt = generated_prompt.strip()

            # Ensure it's within character limit
            if len(generated_prompt) > 1400:
                generated_prompt = generated_prompt[:1400] + "..."

            print(f"✅ Generated LLM prompt ({len(generated_prompt)} chars): {generated_prompt[:100]}...")
            return generated_prompt

        except Exception as e:
            print(f"❌ Error generating LLM prompt: {e}")
            # Fallback to basic prompt
            return self._build_basic_prompt(scene_data, story_context, character_descriptions, image_type)

    def _build_basic_prompt(self, scene_data: Dict[str, str], story_context: Dict[str, Any],
                          character_descriptions: Dict[str, str], image_type: str) -> str:
        """
        Build a basic prompt as fallback when LLM generation fails.
        """
        prompt_parts = [
            f"{scene_data['scene_description']}",
            f"Style: {scene_data.get('visual_style', 'realistic')}",
            f"Mood: {scene_data.get('mood', 'neutral')}",
            f"Genre: {story_context.get('genre', 'fantasy')}",
            "High quality, detailed illustration",
            "Cinematic composition, dramatic lighting",
            "16:9 landscape format"
        ]

        if character_descriptions:
            char_desc = self._format_character_descriptions(character_descriptions)[:200]
            prompt_parts.append(f"Characters: {char_desc}")

        if scene_data.get('key_elements'):
            elements = ', '.join(scene_data.get('key_elements', [])[:5])
            prompt_parts.append(f"Elements: {elements}")

        full_prompt = ". ".join(prompt_parts)
        if len(full_prompt) > 1400:
            full_prompt = full_prompt[:1400] + "..."

        return full_prompt

    def _generate_image_with_dalle(self, prompt: str, scene_data: Dict[str, str], scene_index: int, image_type: str = "beginning") -> Optional[str]:
        """
        Generate an image using OpenAI DALL-E as a fallback.

        Args:
            prompt: The image generation prompt
            scene_data: Scene information
            scene_index: Scene index
            image_type: "beginning" or "end" to indicate which image of the scene

        Returns:
            Path to generated image file or None if failed
        """
        try:
            print(f"🎨 Generating {image_type} image with DALL-E for scene {scene_index + 1}")

            # Create a more concise prompt for DALL-E
            dalle_prompt = f"""
            {scene_data['scene_description']}

            Style: {scene_data.get('visual_style', 'realistic')}
            Mood: {scene_data.get('mood', 'neutral')}
            High quality, detailed illustration, cinematic composition
            """.strip()

            response = self.openai_client.images.generate(
                model="dall-e-3",
                prompt=dalle_prompt,
                size="1792x1024",  # 16:9 aspect ratio
                quality="standard",
                n=1,
            )

            # Download and save the image
            image_url = response.data[0].url
            image_response = requests.get(image_url)
            image_response.raise_for_status()

            # Save the image
            image_filename = f"scene_{scene_index + 1:02d}_{image_type}_{scene_data['timing']}.png"
            image_path = IMAGES_DIR / image_filename

            with open(image_path, 'wb') as f:
                f.write(image_response.content)

            print(f"✅ Successfully generated DALL-E {image_type} image: {image_path}")
            return str(image_path)

        except Exception as e:
            print(f"❌ DALL-E {image_type} image generation failed: {e}")
            return None

    def _build_continuity_context(self, scene_index: int) -> str:
        """
        Build continuity context from previous scenes to maintain visual coherence.
        """
        if scene_index == 0:
            return "This is the first scene - establish the visual style and character appearances."

        # For subsequent scenes, reference previous visual elements
        continuity_elements = []
        story_context = self.story_context

        if story_context.get('genre'):
            continuity_elements.append(f"Maintain {story_context['genre']} genre consistency")

        if story_context.get('visual_style'):
            continuity_elements.append(f"Continue {story_context['visual_style']} visual style")

        if story_context.get('color_palette'):
            continuity_elements.append(f"Use {story_context['color_palette']} color palette")

        if story_context.get('setting'):
            continuity_elements.append(f"Maintain setting consistency: {story_context['setting']}")

        return " | ".join(continuity_elements) if continuity_elements else "Maintain visual consistency with previous scenes."

    def _format_character_descriptions(self, character_descriptions: Dict[str, str]) -> str:
        """
        Format character descriptions for the prompt.
        """
        if not character_descriptions:
            return "No specific character descriptions provided."

        formatted = []
        for char_name, description in character_descriptions.items():
            formatted.append(f"- {char_name}: {description}")

    def generate_image_with_character_reference(self, prompt: str, scene_data: Dict[str, str],
                                              scene_index: int, image_type: str = "beginning",
                                              character_reference_url: str = None) -> Optional[str]:
        """
        Generate an image using Hailou AI with character reference for consistency.

        Args:
            prompt: The image generation prompt
            scene_data: Scene information
            scene_index: Scene index
            image_type: "beginning" or "end" to indicate which image of the scene
            character_reference_url: URL to character reference image

        Returns:
            Path to generated image file or None if failed
        """
        try:
            print(f"🎨 Generating {image_type} image with character reference for scene {scene_index + 1}")

            # Prepare the request payload for Hailou AI with character reference
            payload = {
                "model": "image-01",
                "prompt": prompt,
                "aspect_ratio": "16:9",
                "response_format": "url",
                "n": 1,
                "prompt_optimizer": True
            }

            # Add character reference if available
            if character_reference_url:
                payload["subject_reference"] = [
                    {
                        "type": "character",
                        "image_file": character_reference_url
                    }
                ]

            # Add seed for consistency
            payload["seed"] = scene_index * 1000 + (1 if image_type == "end" else 0)

            response = requests.post(
                HAILOU_IMAGE_GENERATION_URL,
                headers=self.hailou_headers,
                json=payload,
                timeout=60
            )

            response.raise_for_status()
            result = response.json()

            if result.get("base_resp", {}).get("status_code") == 0:
                image_urls = result.get("data", {}).get("image_urls", [])
                if image_urls:
                    # Download the image
                    image_url = image_urls[0]
                    image_response = requests.get(image_url, timeout=30)
                    image_response.raise_for_status()

                    # Save the image
                    image_filename = f"scene_{scene_index + 1:02d}_{image_type}_{scene_data['timing']}.png"
                    image_path = IMAGES_DIR / image_filename

                    with open(image_path, 'wb') as f:
                        f.write(image_response.content)

                    print(f"✅ Successfully generated character-consistent {image_type} image: {image_path}")
                    return str(image_path)
                else:
                    print(f"❌ No image URLs in Hailou AI response")
                    return None
            else:
                error_msg = result.get("base_resp", {}).get("status_msg", "Unknown error")
                print(f"❌ Hailou AI API error: {error_msg}")
                return None

        except requests.exceptions.RequestException as e:
            print(f"❌ Hailou AI request failed: {e}")
            return None
        except Exception as e:
            print(f"❌ Hailou AI character-consistent image generation failed: {e}")
            return None

    def establish_character_reference(self, character_name: str, character_description: str,
                                    scene_index: int = 0) -> Optional[str]:
        """
        Establish a character reference image for consistency across scenes.

        Args:
            character_name: Name of the character
            character_description: Detailed description of the character
            scene_index: Scene index for filename

        Returns:
            Path to character reference image or None if failed
        """
        try:
            print(f"🎭 Establishing character reference for {character_name}")

            # Create a detailed prompt for character reference
            character_prompt = f"""
            Create a detailed character reference portrait for: {character_name}

            CHARACTER DESCRIPTION: {character_description}

            TECHNICAL SPECIFICATIONS:
            - Style: Realistic, detailed character portrait
            - Lighting: Professional studio lighting, clear and well-lit
            - Composition: Close-up portrait, centered framing
            - Quality: High resolution, detailed facial features
            - Aspect Ratio: 1:1 square format for character reference
            - Background: Neutral, simple background to focus on character

            The image should clearly show:
            - Facial features and expressions
            - Hair style and color
            - Eye color and shape
            - Skin tone and texture
            - Any distinctive features or accessories
            - Clothing style and colors

            This will be used as a reference for maintaining character consistency across multiple scenes.
            """

            # Generate character reference image
            payload = {
                "model": "image-01",
                "prompt": character_prompt,
                "aspect_ratio": "1:1",
                "response_format": "url",
                "n": 1,
                "prompt_optimizer": True,
                "seed": 9999  # Special seed for character references
            }

            response = requests.post(
                HAILOU_IMAGE_GENERATION_URL,
                headers=self.hailou_headers,
                json=payload,
                timeout=60
            )

            response.raise_for_status()
            result = response.json()

            if result.get("base_resp", {}).get("status_code") == 0:
                image_urls = result.get("data", {}).get("image_urls", [])
                if image_urls:
                    # Download the image
                    image_url = image_urls[0]
                    image_response = requests.get(image_url, timeout=30)
                    image_response.raise_for_status()

                    # Save the character reference image
                    safe_name = character_name.lower().replace(' ', '_').replace('/', '_').replace('\\', '_')
                    char_filename = f"character_{safe_name}_reference.png"
                    char_path = IMAGES_DIR / char_filename

                    with open(char_path, 'wb') as f:
                        f.write(image_response.content)

                    # Store the character reference URL for future use
                    self.character_references[character_name] = image_url

                    print(f"✅ Successfully created character reference: {char_path}")
                    return str(char_path)
                else:
                    print(f"❌ No image URLs in character reference response")
                    return None
            else:
                error_msg = result.get("base_resp", {}).get("status_msg", "Unknown error")
                print(f"❌ Character reference generation failed: {error_msg}")
                return None

        except Exception as e:
            print(f"❌ Error establishing character reference: {e}")
            return None

    def _create_enhanced_placeholder_image(self, scene_data: Dict[str, str], scene_index: int, image_type: str = "beginning") -> Optional[str]:
        """
        Create an enhanced placeholder image with story context and visual elements.

        Args:
            scene_data: Scene information
            scene_index: Scene index
            image_type: "beginning" or "end" to indicate which image of the scene

        Returns:
            Path to enhanced placeholder image
        """
        try:
            # Create an enhanced placeholder image with story context
            from PIL import Image, ImageDraw, ImageFont

            # Image dimensions (16:9 aspect ratio)
            width, height = 1280, 720

            # Get story context for background color
            story_context = self.story_context
            mood = scene_data.get('mood', story_context.get('mood', 'neutral'))

            # Choose background color based on mood
            bg_colors = {
                'dark': '#1a1a1a',
                'bright': '#f0f8ff',
                'mysterious': '#2c1810',
                'cheerful': '#fff8dc',
                'melancholic': '#4a4a4a',
                'neutral': '#2c3e50'
            }
            bg_color = bg_colors.get(mood.lower(), '#2c3e50')

            # Create image with mood-appropriate background
            img = Image.new('RGB', (width, height), color=bg_color)
            draw = ImageDraw.Draw(img)

            # Try to use a font, fallback to default if not available
            try:
                font_large = ImageFont.truetype("/System/Library/Fonts/Arial.ttf", 32)
                font_medium = ImageFont.truetype("/System/Library/Fonts/Arial.ttf", 20)
                font_small = ImageFont.truetype("/System/Library/Fonts/Arial.ttf", 16)
            except:
                font_large = ImageFont.load_default()
                font_medium = ImageFont.load_default()
                font_small = ImageFont.load_default()

            # Draw title with story context
            title = f"Scene {scene_index + 1} - {image_type.title()} - {story_context.get('genre', 'Story').title()}"
            title_bbox = draw.textbbox((0, 0), title, font=font_large)
            title_width = title_bbox[2] - title_bbox[0]
            draw.text(((width - title_width) // 2, 40), title, fill='white', font=font_large)

            # Draw scene description
            description = scene_data['scene_description']
            # Wrap text
            words = description.split()
            lines = []
            current_line = []

            for word in words:
                current_line.append(word)
                test_line = ' '.join(current_line)
                bbox = draw.textbbox((0, 0), test_line, font=font_medium)
                if bbox[2] - bbox[0] > width - 100:
                    if len(current_line) > 1:
                        lines.append(' '.join(current_line[:-1]))
                        current_line = [word]
                    else:
                        lines.append(word)
                        current_line = []

            if current_line:
                lines.append(' '.join(current_line))

            # Draw lines
            y_offset = 120
            for line in lines[:4]:  # Limit to 4 lines
                line_bbox = draw.textbbox((0, 0), line, font=font_medium)
                line_width = line_bbox[2] - line_bbox[0]
                draw.text(((width - line_width) // 2, y_offset), line, fill='#ecf0f1', font=font_medium)
                y_offset += 30

            # Draw timing
            timing = f"Timing: {scene_data['timing']} | Type: {image_type.title()}"
            timing_bbox = draw.textbbox((0, 0), timing, font=font_small)
            timing_width = timing_bbox[2] - timing_bbox[0]
            draw.text(((width - timing_width) // 2, height - 80), timing, fill='#bdc3c7', font=font_small)

            # Draw key elements
            elements = scene_data.get('key_elements', [])
            if elements:
                elements_text = f"Key elements: {', '.join(elements[:3])}"
                elements_bbox = draw.textbbox((0, 0), elements_text, font=font_small)
                elements_width = elements_bbox[2] - elements_bbox[0]
                draw.text(((width - elements_width) // 2, height - 100), elements_text, fill='#95a5a6', font=font_small)

            # Draw story context information
            context_y = height - 140
            if story_context.get('setting'):
                setting_text = f"Setting: {story_context['setting'][:50]}..."
                setting_bbox = draw.textbbox((0, 0), setting_text, font=font_small)
                setting_width = setting_bbox[2] - setting_bbox[0]
                draw.text(((width - setting_width) // 2, context_y), setting_text, fill='#7f8c8d', font=font_small)
                context_y -= 25

            # Draw visual style
            visual_style = scene_data.get('visual_style', story_context.get('visual_style', 'realistic'))
            style_text = f"Style: {visual_style.title()}"
            style_bbox = draw.textbbox((0, 0), style_text, font=font_small)
            style_width = style_bbox[2] - style_bbox[0]
            draw.text(((width - style_width) // 2, context_y), style_text, fill='#7f8c8d', font=font_small)

            # Save image
            image_filename = f"scene_{scene_index + 1:02d}_{image_type}_{scene_data['timing']}.png"
            image_path = IMAGES_DIR / image_filename
            img.save(image_path)

            return str(image_path)

        except Exception as e:
            print(f"❌ Error creating placeholder image: {e}")
            return None

    def generate_story_images(self, story_text: str, max_images: int = 5) -> List[Dict[str, str]]:
        """
        Generate images for an entire story with beginning and end images for each scene.

        Args:
            story_text: The complete story text
            max_images: Maximum number of scenes (each scene gets 2 images: beginning and end)

        Returns:
            List of dictionaries with scene data and image paths
        """
        print(f"🎨 Starting image generation for story with Hailou AI...")

        # Analyze story for key scenes
        scenes = self.analyze_story_for_images(story_text, max_images)

        if not scenes:
            print("❌ No scenes identified for image generation")
            return []

        # Establish character references for consistency
        print("🎭 Establishing character references for consistency...")
        story_context = self.story_context
        characters = story_context.get('characters', [])

        for character in characters[:3]:  # Limit to first 3 characters
            if character and character.strip():
                # Create a detailed character description
                char_description = f"""
                {character} is a character in this {story_context.get('genre', 'story')} story.
                Setting: {story_context.get('setting', 'unknown')}
                Time Period: {story_context.get('time_period', 'modern')}
                Visual Style: {story_context.get('visual_style', 'realistic')}
                """

                # Try to establish character reference
                char_ref_path = self.establish_character_reference(character, char_description)
                if char_ref_path:
                    print(f"✅ Character reference established for {character}")
                else:
                    print(f"⚠️ Could not establish character reference for {character}")

        generated_images = []

        for i, scene in enumerate(scenes):
            print(f"\n📸 Processing scene {i + 1}/{len(scenes)}")
            print(f"   Description: {scene['scene_description']}")

            # Generate both beginning and end images for this scene
            image_paths = self.generate_image_for_scene(scene, i)

            if image_paths and (image_paths.get('beginning') or image_paths.get('end')):
                scene_data = scene.copy()
                scene_data['beginning_image_path'] = image_paths.get('beginning')
                scene_data['end_image_path'] = image_paths.get('end')
                scene_data['beginning_image_filename'] = os.path.basename(image_paths.get('beginning', '')) if image_paths.get('beginning') else None
                scene_data['end_image_filename'] = os.path.basename(image_paths.get('end', '')) if image_paths.get('end') else None
                generated_images.append(scene_data)
            else:
                print(f"⚠️ Skipping scene {i + 1} due to image generation failure")

        total_images = sum(1 for scene in generated_images for img_type in ['beginning', 'end'] if scene.get(f'{img_type}_image_path'))
        print(f"\n✅ Image generation complete! Generated {total_images} images across {len(generated_images)} scenes")
        return generated_images

    def get_image_base64(self, image_path: str) -> Optional[str]:
        """
        Convert image to base64 for web display.

        Args:
            image_path: Path to the image file

        Returns:
            Base64 encoded image string or None if failed
        """
        try:
            with open(image_path, "rb") as image_file:
                encoded_string = base64.b64encode(image_file.read()).decode('utf-8')
                return encoded_string
        except Exception as e:
            print(f"❌ Error encoding image to base64: {e}")
            return None

    def cleanup_images(self):
        """Clean up generated images."""
        try:
            if IMAGES_DIR.exists():
                for file in IMAGES_DIR.glob("*.png"):
                    file.unlink()
                print("🧹 Cleaned up generated images")
        except Exception as e:
            print(f"❌ Error cleaning up images: {e}")


def generate_images_for_story(story_text: str, max_images: int = 5) -> List[Dict[str, str]]:
    """
    Convenience function to generate images for a story.

    Args:
        story_text: The story text
        max_images: Maximum number of images to generate

    Returns:
        List of scene data with image paths
    """
    try:
        generator = StoryImageGenerator()
        return generator.generate_story_images(story_text, max_images)
    except Exception as e:
        print(f"❌ Error in image generation: {e}")
        return []


if __name__ == "__main__":
    """Test the image generator with a sample story."""

    # Sample story for testing
    test_story = """
    Princess Luna was exploring the enchanted forest when she discovered a
    glowing crystal cave. "What magic is this?" she whispered. A wise old
    owl appeared and said, "This crystal holds the power to save your kingdom,
    but only if you prove yourself worthy." Luna knew her greatest adventure
    was about to begin.
    """

    print("🎨 Testing StoryTeller Image Generator")
    print("=" * 50)

    try:
        # Generate images
        images = generate_images_for_story(test_story, max_images=3)

        if images:
            total_images = sum(1 for scene in images for img_type in ['beginning', 'end'] if scene.get(f'{img_type}_image_filename'))
            print(f"\n✅ Successfully generated {total_images} images across {len(images)} scenes:")
            for i, image_data in enumerate(images, 1):
                print(f"\n{i}. Scene: {image_data['scene_description']}")
                print(f"   Beginning Image: {image_data.get('beginning_image_filename', 'N/A')}")
                print(f"   End Image: {image_data.get('end_image_filename', 'N/A')}")
                print(f"   Timing: {image_data['timing']}")
                print(f"   Elements: {', '.join(image_data.get('key_elements', []))}")
                if image_data.get('scene_progression'):
                    print(f"   Progression: {image_data['scene_progression']}")
        else:
            print("❌ No images were generated")

    except Exception as e:
        print(f"❌ Test failed: {e}")
