#!/usr/bin/env python3
"""
Image Generator Module for StoryTeller
Generates story-matching images using Google Gemini API for visual storytelling.
"""

import os
import json
import base64
import requests
from typing import List, Dict, Optional, Tuple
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
        self.model = genai.GenerativeModel('gemini-2.0-flash-exp')
    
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
            prompt = f"""
            Analyze this story and identify the {max_images} most important visual scenes that would enhance the storytelling experience.
            
            Story: {story_text}
            
            For each scene, provide:
            1. A brief scene description (1-2 sentences)
            2. A detailed image generation prompt (2-3 sentences with visual details)
            3. The approximate timing in the story (beginning, middle, end)
            
            Return ONLY a valid JSON array with this structure:
            [
                {{
                    "scene_number": 1,
                    "scene_description": "Brief description of the scene",
                    "image_prompt": "Detailed prompt for image generation with visual details",
                    "timing": "beginning/middle/end",
                    "key_elements": ["element1", "element2", "element3"]
                }}
            ]
            
            Focus on scenes with:
            - Strong visual elements (settings, characters, actions)
            - Emotional moments
            - Key plot points
            - Atmospheric scenes
            
            IMPORTANT: Return ONLY valid JSON. No additional text.
            """
            
            response = self.model.generate_content(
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
    
    def generate_image_for_scene(self, scene_data: Dict[str, str], scene_index: int) -> Optional[str]:
        """
        Generate an image for a specific scene.
        
        Args:
            scene_data: Dictionary containing scene information
            scene_index: Index of the scene for filename
            
        Returns:
            Path to generated image file or None if failed
        """
        try:
            # Enhanced prompt for better image generation
            enhanced_prompt = f"""
            Create a cinematic, high-quality illustration for this scene:
            
            {scene_data['image_prompt']}
            
            Style: Digital art, cinematic lighting, detailed characters and environment
            Mood: Dramatic and engaging
            Quality: High resolution, professional illustration
            """
            
            # Use Gemini's image generation capabilities
            # Note: This is a placeholder - actual implementation depends on available Gemini image generation API
            print(f"🎨 Generating image for scene {scene_index + 1}: {scene_data['scene_description']}")
            
            # For now, we'll create a placeholder image generation
            # In a real implementation, you would call the actual Gemini image generation API
            image_path = self._create_placeholder_image(scene_data, scene_index)
            
            if image_path:
                print(f"✅ Successfully generated image: {image_path}")
                return str(image_path)
            else:
                print(f"❌ Failed to generate image for scene {scene_index + 1}")
                return None
                
        except Exception as e:
            print(f"❌ Error generating image for scene {scene_index + 1}: {e}")
            return None
    
    def _create_placeholder_image(self, scene_data: Dict[str, str], scene_index: int) -> Optional[str]:
        """
        Create a placeholder image (to be replaced with actual Gemini image generation).
        
        Args:
            scene_data: Scene information
            scene_index: Scene index
            
        Returns:
            Path to placeholder image
        """
        try:
            # Create a simple text-based placeholder image
            from PIL import Image, ImageDraw, ImageFont
            
            # Image dimensions
            width, height = 800, 600
            
            # Create image with gradient background
            img = Image.new('RGB', (width, height), color='#2c3e50')
            draw = ImageDraw.Draw(img)
            
            # Try to use a font, fallback to default if not available
            try:
                font_large = ImageFont.truetype("/System/Library/Fonts/Arial.ttf", 24)
                font_medium = ImageFont.truetype("/System/Library/Fonts/Arial.ttf", 18)
                font_small = ImageFont.truetype("/System/Library/Fonts/Arial.ttf", 14)
            except:
                font_large = ImageFont.load_default()
                font_medium = ImageFont.load_default()
                font_small = ImageFont.load_default()
            
            # Draw title
            title = f"Scene {scene_index + 1}"
            title_bbox = draw.textbbox((0, 0), title, font=font_large)
            title_width = title_bbox[2] - title_bbox[0]
            draw.text(((width - title_width) // 2, 50), title, fill='white', font=font_large)
            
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
                draw.text(((width - elements_width) // 2, height - 50), elements_text, fill='#95a5a6', font=font_small)
            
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
