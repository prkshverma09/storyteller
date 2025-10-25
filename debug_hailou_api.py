#!/usr/bin/env python3
"""
Debug script for Hailou AI image generation
Tests the API calls and prompt engineering to fix scene image generation.
"""

import os
import sys
import requests
import json
from pathlib import Path

# Add the src directory to the path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from storyteller.image_generator import StoryImageGenerator

def test_hailou_api_directly():
    """Test Hailou AI API directly with a simple prompt."""
    
    print("🔧 Testing Hailou AI API directly...")
    
    # Get API key
    api_key = os.getenv("MINIMAX_API_KEY")
    if not api_key:
        print("❌ MINIMAX_API_KEY not found")
        return False
    
    # Test with a simple prompt
    simple_prompt = "A beautiful princess in an enchanted forest, fantasy art style, detailed illustration, cinematic lighting"
    
    print(f"📝 Testing prompt: {simple_prompt}")
    print(f"📏 Prompt length: {len(simple_prompt)} characters")
    
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }
    
    payload = {
        "model": "image-01",
        "prompt": simple_prompt,
        "aspect_ratio": "16:9",
        "response_format": "url",
        "n": 1,
        "prompt_optimizer": True
    }
    
    try:
        print("🚀 Making API request...")
        response = requests.post(
            "https://api.minimax.io/v1/image_generation",
            headers=headers,
            json=payload,
            timeout=60
        )
        
        print(f"📊 Response status: {response.status_code}")
        print(f"📄 Response headers: {dict(response.headers)}")
        
        if response.status_code == 200:
            result = response.json()
            print(f"✅ API Response: {json.dumps(result, indent=2)}")
            
            if result.get("base_resp", {}).get("status_code") == 0:
                image_urls = result.get("data", {}).get("image_urls", [])
                if image_urls:
                    print(f"🎨 Image URL: {image_urls[0]}")
                    
                    # Download and save the image
                    image_response = requests.get(image_urls[0], timeout=30)
                    image_response.raise_for_status()
                    
                    test_image_path = Path("story_images") / "test_hailou_direct.png"
                    test_image_path.parent.mkdir(exist_ok=True)
                    
                    with open(test_image_path, 'wb') as f:
                        f.write(image_response.content)
                    
                    print(f"✅ Test image saved: {test_image_path}")
                    return True
                else:
                    print("❌ No image URLs in response")
                    return False
            else:
                error_msg = result.get("base_resp", {}).get("status_msg", "Unknown error")
                print(f"❌ API error: {error_msg}")
                return False
        else:
            print(f"❌ HTTP error: {response.status_code}")
            print(f"Response: {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ Exception: {e}")
        return False

def test_improved_prompts():
    """Test with improved prompts for better scene generation."""
    
    print("\n🎨 Testing improved prompts...")
    
    try:
        generator = StoryImageGenerator()
        
        # Create a better prompt for scene generation
        improved_prompt = """
        Princess Luna discovers a glowing crystal cave in an enchanted forest. 
        She stands before a magnificent cave entrance with glowing blue crystals embedded in the walls. 
        Ancient mystical symbols are carved into the stone. Soft magical light emanates from the crystals, 
        creating an ethereal atmosphere. The forest around is dark and mysterious with tall ancient trees. 
        Fantasy art style, detailed illustration, cinematic composition, dramatic lighting, vibrant colors, 
        high quality digital painting, 16:9 landscape format.
        """.strip()
        
        print(f"📝 Improved prompt: {improved_prompt}")
        print(f"📏 Prompt length: {len(improved_prompt)} characters")
        
        # Test the improved prompt
        result = generator.generate_image_with_hailou(
            improved_prompt, 
            {"timing": "beginning"}, 
            0, 
            "test"
        )
        
        if result:
            print(f"✅ Improved prompt test successful: {result}")
            return True
        else:
            print("❌ Improved prompt test failed")
            return False
            
    except Exception as e:
        print(f"❌ Improved prompt test error: {e}")
        return False

def test_scene_generation():
    """Test actual scene generation with the current system."""
    
    print("\n📸 Testing scene generation...")
    
    try:
        generator = StoryImageGenerator()
        
        # Simple test story
        test_story = """
        Princess Luna discovers a glowing crystal cave in the enchanted forest. 
        She touches the crystal and is transformed by its power.
        """
        
        print("🎬 Generating images for test story...")
        images = generator.generate_story_images(test_story, max_images=1)
        
        if images:
            print(f"✅ Generated {len(images)} scenes")
            for i, scene in enumerate(images):
                print(f"Scene {i+1}: {scene['scene_description']}")
                print(f"  Beginning: {scene.get('beginning_image_filename', 'N/A')}")
                print(f"  End: {scene.get('end_image_filename', 'N/A')}")
            return True
        else:
            print("❌ No scenes generated")
            return False
            
    except Exception as e:
        print(f"❌ Scene generation test error: {e}")
        return False

if __name__ == "__main__":
    print("🔍 Hailou AI Debug Tests")
    print("=" * 50)
    
    # Test 1: Direct API call
    success1 = test_hailou_api_directly()
    
    # Test 2: Improved prompts
    success2 = test_improved_prompts()
    
    # Test 3: Scene generation
    success3 = test_scene_generation()
    
    print("\n" + "=" * 50)
    print("📊 Debug Results:")
    print(f"   Direct API Test: {'✅ PASSED' if success1 else '❌ FAILED'}")
    print(f"   Improved Prompts: {'✅ PASSED' if success2 else '❌ FAILED'}")
    print(f"   Scene Generation: {'✅ PASSED' if success3 else '❌ FAILED'}")
    
    if success1 and success2 and success3:
        print("\n🎉 All debug tests passed!")
    else:
        print("\n⚠️ Some tests failed. Check the output above for details.")
