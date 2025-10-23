#!/usr/bin/env python3
"""
Setup script for StoryTeller with story conversion feature.
This script helps install the required dependencies and set up the environment.
"""

import os
import sys
import subprocess
import shutil

def check_python_version():
    """Check if Python version is compatible."""
    if sys.version_info < (3, 8):
        print("❌ Error: Python 3.8 or higher is required.")
        print(f"Current version: {sys.version}")
        return False
    print(f"✅ Python version {sys.version.split()[0]} is compatible")
    return True

def install_dependencies():
    """Install required dependencies."""
    print("\n📦 Installing dependencies...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("✅ Dependencies installed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to install dependencies: {e}")
        return False

def setup_environment():
    """Set up environment file."""
    print("\n🔧 Setting up environment...")

    if os.path.exists(".env"):
        print("✅ .env file already exists")
        return True

    if os.path.exists("env.example"):
        try:
            shutil.copy("env.example", ".env")
            print("✅ Created .env file from env.example")
            print("⚠️  Please edit .env file and add your API keys:")
            print("   - DEEPGRAM_API_KEY (required for audio generation)")
            print("   - GOOGLE_API_KEY (required for story conversion)")
            print("   Get your Google API key from: https://makersuite.google.com/app/apikey")
            return True
        except Exception as e:
            print(f"❌ Failed to create .env file: {e}")
            return False
    else:
        print("❌ env.example file not found")
        return False

def test_imports():
    """Test if all required modules can be imported."""
    print("\n🧪 Testing imports...")

    try:
        import google.generativeai as genai
        print("✅ Google Generative AI module imported successfully")
    except ImportError as e:
        print(f"❌ Failed to import Google Generative AI: {e}")
        return False

    try:
        import deepgram
        print("✅ Deepgram module imported successfully")
    except ImportError as e:
        print(f"❌ Failed to import Deepgram: {e}")
        return False

    try:
        from dotenv import load_dotenv
        print("✅ python-dotenv module imported successfully")
    except ImportError as e:
        print(f"❌ Failed to import python-dotenv: {e}")
        return False

    return True

def main():
    """Main setup function."""
    print("🎭 StoryTeller Setup Script")
    print("=" * 50)

    # Check Python version
    if not check_python_version():
        sys.exit(1)

    # Install dependencies
    if not install_dependencies():
        sys.exit(1)

    # Set up environment
    if not setup_environment():
        sys.exit(1)

    # Test imports
    if not test_imports():
        print("\n❌ Some modules failed to import. Please check your installation.")
        sys.exit(1)

    print("\n🎉 Setup completed successfully!")
    print("\nNext steps:")
    print("1. Edit .env file and add your API keys")
    print("2. Run: python test_story_conversion.py")
    print("3. Or run: python src/storyteller/example.py")

if __name__ == "__main__":
    main()
