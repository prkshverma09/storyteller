#!/usr/bin/env python3
"""
Image Generator Module for StoryTeller
Generates story-matching images using Google Gemini API for visual storytelling.
"""

import os
import json
import base64
import requests
from typing import List, Dict, Optional, Tuple, Any
from pathlib import Path
import google.generativeai as genai
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configuration
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
IMAGES_DIR = Path("story_images")
IMAGES_DIR.mkdir(exist_ok=True)

class StoryImageGenerator:
    """Generates images for story segments using Gemini API."""

    def __init__(self):
        """Initialize the image generator."""
        if not GOOGLE_API_KEY:
            raise ValueError("GOOGLE_API_KEY environment variable is required.")
        
        genai.configure(api_key=GOOGLE_API_KEY)
        self.text_model = genai.GenerativeModel('gemini-2.0-flash-exp')
        self.image_model = genai.GenerativeModel('gemini-2.5-flash-image')
        self.story_context = {}  # Store story context for continuity

    def analyze_story_for_images(self, story_text: str, max_images: int = 5) -> List[Dict[str, str]]:
        """
        Analyze story and identify key scenes for image generation.

        Args:
            story_text: The complete story text
            max_images: Maximum number of images to generate

        Returns:
            List of dictionaries with scene descriptions and prompts
        """
        try:
            # First, extract story themes and character descriptions
            story_analysis = self._analyze_story_themes(story_text)
            
            prompt = f"""
            Analyze this story and identify the {max_images} most important visual scenes for image generation.
            
            Story: {story_text}
            
            Story Analysis:
            - Genre: {story_analysis.get('genre', 'unknown')}
            - Setting: {story_analysis.get('setting', 'unknown')}
            - Main Characters: {', '.join(story_analysis.get('characters', []))}
            - Visual Style: {story_analysis.get('visual_style', 'realistic')}
            - Mood: {story_analysis.get('mood', 'neutral')}
            
            For each scene, provide:
            1. A brief scene description (1-2 sentences)
            2. A detailed image generation prompt with specific visual details
            3. The approximate timing in the story (beginning, middle, end)
            4. Character descriptions for consistency
            5. Visual style elements to maintain coherence
            
            Return ONLY a valid JSON array with this structure:
            [
                {{
                    "scene_number": 1,
                    "scene_description": "Brief description of the scene",
                    "image_prompt": "Detailed prompt for image generation with visual details, character descriptions, setting, lighting, composition, and style",
                    "timing": "beginning/middle/end",
                    "key_elements": ["element1", "element2", "element3"],
                    "character_descriptions": {{"character_name": "detailed visual description"}},
                    "visual_style": "specific style elements for consistency",
                    "mood": "emotional tone of the scene"
                }}
            ]
            
            Focus on scenes with:
            - Strong visual elements (settings, characters, actions)
            - Emotional moments
            - Key plot points
            - Atmospheric scenes
            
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
    
    def generate_image_for_scene(self, scene_data: Dict[str, str], scene_index: int) -> Optional[str]:
        """
        Generate an actual image for a specific scene using Gemini image generation.
        
        Args:
            scene_data: Dictionary containing scene information
            scene_index: Index of the scene for filename
            
        Returns:
            Path to generated image file or None if failed
        """
        try:
            # Build comprehensive prompt with story context and continuity
            story_context = self.story_context
            character_descriptions = scene_data.get('character_descriptions', {})
            visual_style = scene_data.get('visual_style', story_context.get('visual_style', 'realistic'))
            mood = scene_data.get('mood', story_context.get('mood', 'neutral'))
            
            # Create continuity context from previous scenes
            continuity_context = self._build_continuity_context(scene_index)
            
            enhanced_prompt = f"""
            Create a high-quality, cinematic illustration for this story scene:
            
            SCENE: {scene_data['scene_description']}
            
            DETAILED PROMPT: {scene_data['image_prompt']}
            
            STORY CONTEXT:
            - Genre: {story_context.get('genre', 'unknown')}
            - Setting: {story_context.get('setting', 'unknown')}
            - Visual Style: {visual_style}
            - Mood: {mood}
            - Color Palette: {story_context.get('color_palette', 'neutral')}
            - Time Period: {story_context.get('time_period', 'modern')}
            
            CHARACTER DESCRIPTIONS FOR CONSISTENCY:
            {self._format_character_descriptions(character_descriptions)}
            
            CONTINUITY CONTEXT:
            {continuity_context}
            
            TECHNICAL SPECIFICATIONS:
            - Style: {visual_style}, cinematic composition
            - Lighting: Dramatic, atmospheric lighting that matches the mood
            - Composition: Professional, engaging composition
            - Quality: High resolution, detailed, professional illustration
            - Aspect Ratio: 16:9 landscape format
            - Color: {story_context.get('color_palette', 'neutral')} color palette
            
            Ensure visual consistency with the story's established themes and maintain character appearance across scenes.
            """
            
            print(f"🎨 Generating actual image for scene {scene_index + 1}: {scene_data['scene_description']}")
            
            # Use Gemini's actual image generation
            try:
                response = self.image_model.generate_content(
                    enhanced_prompt,
                    generation_config=genai.types.GenerationConfig(
                        temperature=0.7,
                        max_output_tokens=1000,
                    )
                )
                
                # Check if response contains image data
                if hasattr(response, 'parts') and response.parts:
                    for part in response.parts:
                        if hasattr(part, 'inline_data') and part.inline_data:
                            # Save the generated image
                            image_data = part.inline_data.data
                            image_filename = f"scene_{scene_index + 1:02d}_{scene_data['timing']}.png"
                            image_path = IMAGES_DIR / image_filename
                            
                            with open(image_path, 'wb') as f:
                                f.write(base64.b64decode(image_data))
                            
                            print(f"✅ Successfully generated actual image: {image_path}")
                            return str(image_path)
                
                # If no image data found, fall back to placeholder
                print("⚠️ No image data in response, creating enhanced placeholder")
                return self._create_enhanced_placeholder_image(scene_data, scene_index)
                
            except Exception as img_error:
                print(f"⚠️ Image generation failed: {img_error}, creating enhanced placeholder")
                return self._create_enhanced_placeholder_image(scene_data, scene_index)
                
        except Exception as e:
            print(f"❌ Error generating image for scene {scene_index + 1}: {e}")
            return self._create_enhanced_placeholder_image(scene_data, scene_index)
    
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
        
        return "\n".join(formatted)
    
    def _create_enhanced_placeholder_image(self, scene_data: Dict[str, str], scene_index: int) -> Optional[str]:
        """
        Create an enhanced placeholder image with story context and visual elements.

        Args:
            scene_data: Scene information
            scene_index: Scene index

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
            title = f"Scene {scene_index + 1} - {story_context.get('genre', 'Story').title()}"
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
            timing = f"Timing: {scene_data['timing']}"
            timing_bbox = draw.textbbox((0, 0), timing, font=font_small)
            timing_width = timing_bbox[2] - timing_bbox[0]
            draw.text(((width - timing_width) // 2, height - 80), timing, fill='#bdc3c7', font=font_small)

            # Draw key elements
            elements = scene_data.get('key_elements', [])
            if elements:
                elements_text = f"Key elements: {', '.join(elements[:3])}"
                elements_bbox = draw.textbbox((0, 0), elements_text, font=font_small)
                elements_width = elements_bbox[2] - elements_bbox[0]
                draw.text(((width - elements_width) // 2, height - 80), elements_text, fill='#95a5a6', font=font_small)
            
            # Draw story context information
            context_y = height - 120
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
            image_filename = f"scene_{scene_index + 1:02d}_{scene_data['timing']}.png"
            image_path = IMAGES_DIR / image_filename
            img.save(image_path)

            return str(image_path)

        except Exception as e:
            print(f"❌ Error creating placeholder image: {e}")
            return None

    def generate_story_images(self, story_text: str, max_images: int = 5) -> List[Dict[str, str]]:
        """
        Generate images for an entire story.

        Args:
            story_text: The complete story text
            max_images: Maximum number of images to generate

        Returns:
            List of dictionaries with scene data and image paths
        """
        print(f"🎨 Starting image generation for story...")

        # Analyze story for key scenes
        scenes = self.analyze_story_for_images(story_text, max_images)

        if not scenes:
            print("❌ No scenes identified for image generation")
            return []

        generated_images = []

        for i, scene in enumerate(scenes):
            print(f"\n📸 Processing scene {i + 1}/{len(scenes)}")
            print(f"   Description: {scene['scene_description']}")

            # Generate image for this scene
            image_path = self.generate_image_for_scene(scene, i)

            if image_path:
                scene_data = scene.copy()
                scene_data['image_path'] = image_path
                scene_data['image_filename'] = os.path.basename(image_path)
                generated_images.append(scene_data)
            else:
                print(f"⚠️ Skipping scene {i + 1} due to image generation failure")

        print(f"\n✅ Image generation complete! Generated {len(generated_images)} images")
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
            print(f"\n✅ Successfully generated {len(images)} images:")
            for i, image_data in enumerate(images, 1):
                print(f"\n{i}. Scene: {image_data['scene_description']}")
                print(f"   Image: {image_data['image_filename']}")
                print(f"   Timing: {image_data['timing']}")
                print(f"   Elements: {', '.join(image_data.get('key_elements', []))}")
        else:
            print("❌ No images were generated")

    except Exception as e:
        print(f"❌ Test failed: {e}")
