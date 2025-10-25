#!/usr/bin/env python3
"""
StoryTeller Web Application Launcher
Simple script to start the Streamlit web application.
"""

import subprocess
import sys
import os

def main():
    """Launch the StoryTeller web application."""
    print("🎭 StoryTeller Web Application Launcher")
    print("=" * 50)
    print("✨ NEW: Immersive Story Narration with synchronized images and audio!")
    print("=" * 50)

    # Check if we're in the right directory
    if not os.path.exists("storyteller_webapp.py"):
        print("❌ Error: storyteller_webapp.py not found!")
        print("Please run this script from the StoryTeller project directory.")
        return False

    # Check if virtual environment is activated
    if not hasattr(sys, 'real_prefix') and not (hasattr(sys, 'base_prefix') and sys.base_prefix != sys.prefix):
        print("⚠️  Warning: Virtual environment not detected.")
        print("It's recommended to activate the virtual environment first:")
        print("  source venv/bin/activate")
        print()

    # Check API keys
    google_key = os.getenv("GOOGLE_API_KEY")
    deepgram_key = os.getenv("DEEPGRAM_API_KEY")

    print("🔑 API Key Status:")
    print(f"  Google API Key: {'✅ Found' if google_key else '❌ Missing'}")
    print(f"  Deepgram API Key: {'✅ Found' if deepgram_key else '❌ Missing'}")

    if not google_key or not deepgram_key:
        print("\n⚠️  Warning: Missing API keys!")
        print("The web application will show error messages without API keys.")
        print("To get API keys:")
        print("  Google: https://makersuite.google.com/app/apikey")
        print("  Deepgram: https://console.deepgram.com/")
        print()

    print("🚀 Starting StoryTeller Web Application...")
    print("📱 The application will open in your web browser.")
    print("🌐 URL: http://localhost:8501")
    print("\n💡 Tips:")
    print("  - Use Ctrl+C to stop the application")
    print("  - Refresh the page if it doesn't load")
    print("  - Check the terminal for any error messages")
    print("  - Try the new '🎬 View Narration' feature for immersive storytelling!")
    print()

    try:
        # Launch Streamlit
        subprocess.run([
            sys.executable, "-m", "streamlit", "run", "storyteller_webapp.py",
            "--server.port", "8501",
            "--server.headless", "false"
        ])
    except KeyboardInterrupt:
        print("\n👋 StoryTeller web application stopped.")
    except Exception as e:
        print(f"\n❌ Error starting web application: {e}")
        return False

    return True

if __name__ == "__main__":
    main()
