#!/usr/bin/env python3
"""
Simple DALL-E Test - Generate One Visual Image
This script demonstrates how to generate actual visual images using DALL-E.
"""

import os
from dotenv import load_dotenv
from openai import OpenAI

def test_single_dalle_image():
    """Test generating a single image with DALL-E."""

    print("🎨 Simple DALL-E Image Generation Test")
    print("=" * 50)

    # Load environment variables
    load_dotenv()

    # Check if OpenAI API key is available
    openai_key = os.getenv("OPENAI_API_KEY")
    if not openai_key or openai_key == "your_openai_api_key_here":
        print("❌ OpenAI API key not found!")
        print("\n📝 To get actual visual images, you need to:")
        print("1. Go to https://platform.openai.com/api-keys")
        print("2. Create a new API key")
        print("3. Add it to your .env file:")
        print("   OPENAI_API_KEY=sk-your-actual-key-here")
        print("4. Run this test again")
        return False

    try:
        # Initialize OpenAI client
        client = OpenAI(api_key=openai_key)

        print("🎨 Generating a visual image with DALL-E...")

        # Generate a simple test image
        response = client.images.generate(
            model="dall-e-3",
            prompt="A detective in a dimly lit old library, surrounded by towering bookshelves, looking perplexed at empty spaces where books should be. Digital art style, cinematic lighting, mysterious atmosphere.",
            size="1792x1024",
            quality="standard",
            n=1,
        )

        # Download and save the image
        image_url = response.data[0].url
        print(f"✅ Image generated successfully!")
        print(f"🔗 Image URL: {image_url}")

        # Save the image
        import requests
        image_response = requests.get(image_url)
        image_response.raise_for_status()

        with open("test_visual_image.png", "wb") as f:
            f.write(image_response.content)

        print(f"💾 Image saved as: test_visual_image.png")
        print(f"📏 Image size: {len(image_response.content) / 1024:.1f} KB")

        print("\n🎉 SUCCESS! You now have a real visual image!")
        print("🚀 Your StoryTeller can generate actual visual story images!")

        return True

    except Exception as e:
        print(f"❌ Error: {e}")
        return False

if __name__ == "__main__":
    success = test_single_dalle_image()
    if not success:
        print("\n💡 Add your OpenAI API key to get actual visual images!")
