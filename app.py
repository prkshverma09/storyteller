#!/usr/bin/env python3
"""
StoryTeller Multi-Page Application
Main application file that handles routing between different pages.
"""

import streamlit as st
import os
import sys

# Add the src directory to the Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

# Page configuration
st.set_page_config(
    page_title="StoryTeller - AI Audio Drama Generator",
    page_icon="🎭",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Import page modules
try:
    from storyteller_webapp import main as home_page
    from story_narration_page import main as narration_page
except ImportError as e:
    st.error(f"Failed to import page modules: {e}")
    st.stop()

def main():
    """Main application with page routing."""

    # Sidebar navigation
    st.sidebar.markdown("## 🧭 Navigation")

    pages = {
        "🏠 Home": "home",
        "🎬 Story Narration": "narration"
    }

    selected_page = st.sidebar.selectbox("Go to:", list(pages.keys()))

    # Page routing
    if pages[selected_page] == "home":
        home_page()
    elif pages[selected_page] == "narration":
        narration_page()

    # Footer
    st.markdown("---")
    st.markdown("""
    <div style="text-align: center; color: #666; padding: 2rem;">
        <p>🎭 StoryTeller - Powered by Google Gemini, Deepgram & Hailou AI</p>
        <p>Transform your stories into immersive audio-visual experiences</p>
    </div>
    """, unsafe_allow_html=True)

if __name__ == "__main__":
    main()
