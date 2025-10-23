#!/usr/bin/env python3
"""
Setup script for StoryTeller Audio Drama Generator.
This script helps you set up the environment and dependencies.
"""

import os
import sys
import subprocess
from pathlib import Path


def check_python_version():
    """Check if Python version is compatible."""
    if sys.version_info < (3, 8):
        print("❌ Python 3.8 or higher is required.")
        print(f"Current version: {sys.version}")
        return False
    print(f"✅ Python version {sys.version.split()[0]} is compatible")
    return True


def install_dependencies():
    """Install required dependencies."""
    print("📦 Installing dependencies...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("✅ Dependencies installed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to install dependencies: {e}")
        return False


def setup_environment():
    """Set up environment variables."""
    env_file = Path(".env")
    env_example = Path("env.example")

    if not env_file.exists():
        if env_example.exists():
            print("📝 Creating .env file from template...")
            env_file.write_text(env_example.read_text())
            print("✅ .env file created")
            print("⚠️  Please edit .env file and add your Deepgram API key")
        else:
            print("❌ env.example file not found")
            return False
    else:
        print("✅ .env file already exists")

    return True


def check_deepgram_key():
    """Check if Deepgram API key is configured."""
    from dotenv import load_dotenv
    load_dotenv()

    api_key = os.getenv("DEEPGRAM_API_KEY")
    if not api_key or api_key == "your_deepgram_api_key_here":
        print("⚠️  Deepgram API key not configured")
        print("   Please edit .env file and set DEEPGRAM_API_KEY")
        return False

    print("✅ Deepgram API key is configured")
    return True


def create_directories():
    """Create necessary directories."""
    directories = ["audio_segments", "logs", "data"]

    for directory in directories:
        Path(directory).mkdir(exist_ok=True)
        print(f"✅ Created directory: {directory}")


def main():
    """Main setup function."""
    print("🎭 StoryTeller Audio Drama Generator Setup")
    print("=" * 50)

    # Check Python version
    if not check_python_version():
        return False

    # Install dependencies
    if not install_dependencies():
        return False

    # Setup environment
    if not setup_environment():
        return False

    # Create directories
    create_directories()

    # Check API key
    api_key_configured = check_deepgram_key()

    print("\n" + "=" * 50)
    if api_key_configured:
        print("🎉 Setup complete! You can now run the audio drama generator.")
        print("Run: python src/storyteller/example.py")
    else:
        print("⚠️  Setup almost complete!")
        print("1. Get your Deepgram API key from: https://console.deepgram.com/")
        print("2. Edit .env file and set DEEPGRAM_API_KEY")
        print("3. Run: python src/storyteller/example.py")

    return True


if __name__ == "__main__":
    main()
