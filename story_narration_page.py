#!/usr/bin/env python3
"""
Story Narration Page for StoryTeller
A dedicated page for immersive story narration with synchronized images and audio.
"""

import streamlit as st
import os
import sys
import time
import base64
import json
from pathlib import Path
from typing import List, Dict, Optional, Tuple
import wave

# Add the src directory to the Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

# Import StoryTeller functions
try:
    from storyteller.example import build_audio_drama, convert_story_to_drama_script
    from storyteller.image_generator import StoryImageGenerator
except ImportError as e:
    st.error(f"Failed to import StoryTeller functions: {e}")
    st.stop()

# Page configuration
st.set_page_config(
    page_title="StoryTeller - Immersive Narration",
    page_icon="🎬",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for immersive storytelling
st.markdown("""
<style>
    .narration-container {
        background: linear-gradient(135deg, #1e3c72 0%, #2a5298 100%);
        color: white;
        padding: 2rem;
        border-radius: 15px;
        margin: 1rem 0;
        box-shadow: 0 10px 30px rgba(0,0,0,0.3);
    }

    .scene-display {
        background: rgba(255, 255, 255, 0.1);
        backdrop-filter: blur(10px);
        border-radius: 15px;
        padding: 2rem;
        margin: 1rem 0;
        border: 1px solid rgba(255, 255, 255, 0.2);
        transition: all 0.3s ease;
    }

    .scene-display.active {
        background: rgba(255, 255, 255, 0.2);
        border: 2px solid #ffd700;
        box-shadow: 0 0 20px rgba(255, 215, 0, 0.5);
    }

    .scene-image {
        border-radius: 10px;
        box-shadow: 0 8px 25px rgba(0,0,0,0.3);
        transition: transform 0.3s ease;
    }

    .scene-image:hover {
        transform: scale(1.02);
    }

    .audio-controls {
        background: rgba(0, 0, 0, 0.3);
        border-radius: 10px;
        padding: 1rem;
        margin: 1rem 0;
        text-align: center;
    }

    .progress-container {
        background: rgba(255, 255, 255, 0.1);
        border-radius: 10px;
        padding: 1rem;
        margin: 1rem 0;
    }

    .story-title {
        text-align: center;
        font-size: 2.5rem;
        font-weight: bold;
        margin-bottom: 1rem;
        text-shadow: 2px 2px 4px rgba(0,0,0,0.5);
    }

    .scene-title {
        font-size: 1.5rem;
        font-weight: bold;
        margin-bottom: 1rem;
        color: #ffd700;
    }

    .scene-description {
        font-size: 1.1rem;
        line-height: 1.6;
        margin-bottom: 1rem;
        color: #f0f0f0;
    }

    .timing-badge {
        display: inline-block;
        background: rgba(255, 215, 0, 0.2);
        color: #ffd700;
        padding: 0.3rem 0.8rem;
        border-radius: 20px;
        font-size: 0.9rem;
        margin: 0.2rem;
        border: 1px solid rgba(255, 215, 0, 0.3);
    }

    .character-badge {
        display: inline-block;
        background: rgba(0, 150, 255, 0.2);
        color: #00aaff;
        padding: 0.3rem 0.8rem;
        border-radius: 20px;
        font-size: 0.9rem;
        margin: 0.2rem;
        border: 1px solid rgba(0, 150, 255, 0.3);
    }

    .loading-animation {
        display: inline-block;
        width: 20px;
        height: 20px;
        border: 3px solid rgba(255,255,255,.3);
        border-radius: 50%;
        border-top-color: #fff;
        animation: spin 1s ease-in-out infinite;
    }

    @keyframes spin {
        to { transform: rotate(360deg); }
    }

    .fade-in {
        animation: fadeIn 0.5s ease-in;
    }

    @keyframes fadeIn {
        from { opacity: 0; transform: translateY(20px); }
        to { opacity: 1; transform: translateY(0); }
    }
</style>
""", unsafe_allow_html=True)

class StoryNarrationManager:
    """Manages the story narration experience with synchronized images and audio."""

    def __init__(self):
        self.audio_file = "final_drama.wav"
        self.images_dir = Path("story_images")
        self.current_scene = 0
        self.total_scenes = 0
        self.scenes_data = []
        self.script_data = []
        self.audio_duration = 0

    def analyze_audio_duration(self) -> float:
        """Analyze the duration of the generated audio file."""
        try:
            if os.path.exists(self.audio_file):
                with wave.open(self.audio_file, 'rb') as wav_file:
                    frames = wav_file.getnframes()
                    sample_rate = wav_file.getframerate()
                    duration = frames / float(sample_rate)
                    return duration
            return 0
        except Exception as e:
            st.error(f"Error analyzing audio duration: {e}")
            return 0

    def load_scenes_data(self, scenes: List[Dict]) -> None:
        """Load and process scenes data for narration."""
        self.scenes_data = scenes
        self.total_scenes = len(scenes)

        # Calculate timing for each scene based on audio duration
        if self.audio_duration > 0 and self.total_scenes > 0:
            time_per_scene = self.audio_duration / self.total_scenes
            for i, scene in enumerate(self.scenes_data):
                scene['start_time'] = i * time_per_scene
                scene['end_time'] = (i + 1) * time_per_scene
                scene['duration'] = time_per_scene

    def load_script_data(self, script: List[Dict]) -> None:
        """Load and process script data for narration."""
        self.script_data = script

    def get_current_scene_data(self) -> Optional[Dict]:
        """Get the current scene data."""
        if 0 <= self.current_scene < len(self.scenes_data):
            return self.scenes_data[self.current_scene]
        return None

    def get_scene_progress(self) -> float:
        """Get the current scene progress as a percentage."""
        if self.total_scenes > 0:
            return (self.current_scene + 1) / self.total_scenes
        return 0

    def get_audio_progress(self, current_time: float) -> float:
        """Get the audio progress as a percentage."""
        if self.audio_duration > 0:
            return min(current_time / self.audio_duration, 1.0)
        return 0

def create_story_narration_page():
    """Create the main story narration page."""

    # Initialize session state
    if 'narration_manager' not in st.session_state:
        st.session_state.narration_manager = StoryNarrationManager()

    if 'story_generated' not in st.session_state:
        st.session_state.story_generated = False

    if 'current_scene' not in st.session_state:
        st.session_state.current_scene = 0

    if 'audio_time' not in st.session_state:
        st.session_state.audio_time = 0

    manager = st.session_state.narration_manager

    # Header
    st.markdown("""
    <div class="narration-container">
        <div class="story-title">🎬 Immersive Story Narration</div>
        <p style="text-align: center; font-size: 1.2rem; margin-bottom: 0;">
            Experience your story with synchronized images and audio drama
        </p>
    </div>
    """, unsafe_allow_html=True)

    # Check if story has been generated
    if not st.session_state.story_generated:
        show_story_generation_interface()
    else:
        show_narration_interface(manager)

def show_story_generation_interface():
    """Show the interface for generating story content."""

    st.markdown("### 📝 Generate Your Story Experience")

    # Story input
    story_text = st.text_area(
        "Enter your story:",
        height=200,
        placeholder="Once upon a time, there was a brave knight named Sir Arthur who embarked on a quest to save the kingdom...",
        help="Enter any story text. The AI will create images and convert it into an audio drama."
    )

    # Generation options
    col1, col2, col3 = st.columns([1, 1, 1])

    with col1:
        max_images = st.slider("Number of scenes", 3, 8, 5)

    with col2:
        image_quality = st.selectbox("Image Quality", ["Standard", "High", "Ultra"])

    with col3:
        audio_quality = st.selectbox("Audio Quality", ["Standard", "High", "Premium"])

    # Generate button
    if st.button("🎬 Generate Complete Story Experience", type="primary", use_container_width=True):
        if not story_text.strip():
            st.error("Please enter a story first!")
        else:
            generate_complete_story_experience(story_text, max_images, image_quality, audio_quality)

def generate_complete_story_experience(story_text: str, max_images: int, image_quality: str, audio_quality: str):
    """Generate the complete story experience with images and audio."""

    manager = st.session_state.narration_manager

    # Create progress containers
    progress_container = st.container()
    status_container = st.container()

    with progress_container:
        progress_bar = st.progress(0)
        status_text = st.empty()

    try:
        # Step 1: Generate images
        status_text.text("🎨 Step 1: Generating story images...")
        progress_bar.progress(10)

        generator = StoryImageGenerator()
        scenes = generator.generate_story_images(story_text, max_images)

        if not scenes:
            st.error("❌ Failed to generate images. Please check your API keys.")
            return

        progress_bar.progress(40)
        status_text.text(f"✅ Generated {len(scenes)} scenes. Converting to audio drama...")

        # Step 2: Convert to script
        progress_bar.progress(50)
        status_text.text("📝 Step 2: Converting story to drama script...")

        script = convert_story_to_drama_script(story_text)

        if not script:
            st.error("❌ Failed to convert story to script. Please check your Google API key.")
            return

        progress_bar.progress(70)
        status_text.text(f"✅ Generated {len(script)} script lines. Creating audio...")

        # Step 3: Generate audio
        progress_bar.progress(80)
        status_text.text("🎵 Step 3: Generating audio drama...")

        success = build_audio_drama(drama_script=script)

        if not success:
            st.error("❌ Failed to generate audio. Please check your Deepgram API key.")
            return

        progress_bar.progress(100)
        status_text.text("✅ Complete story experience generated!")

        # Load data into manager
        manager.load_scenes_data(scenes)
        manager.load_script_data(script)
        manager.audio_duration = manager.analyze_audio_duration()

        # Update session state
        st.session_state.story_generated = True
        st.session_state.current_scene = 0
        st.session_state.audio_time = 0

        st.success("🎉 Your immersive story experience is ready!")
        st.rerun()

    except Exception as e:
        st.error(f"❌ Error generating story experience: {str(e)}")
    finally:
        progress_bar.empty()
        status_text.empty()

def show_narration_interface(manager: StoryNarrationManager):
    """Show the main narration interface."""

    # Audio controls
    show_audio_controls(manager)

    # Scene navigation
    show_scene_navigation(manager)

    # Current scene display
    show_current_scene(manager)

    # Scene gallery
    show_scene_gallery(manager)

    # Script display
    show_script_display(manager)

def show_audio_controls(manager: StoryNarrationManager):
    """Show audio controls and progress."""

    st.markdown("### 🎵 Audio Controls")

    col1, col2, col3 = st.columns([2, 1, 1])

    with col1:
        # Audio player
        if os.path.exists(manager.audio_file):
            with open(manager.audio_file, "rb") as f:
                audio_bytes = f.read()

            # Custom audio player with time tracking
            st.audio(audio_bytes, format="audio/wav")

            # Manual time input for testing
            current_time = st.slider(
                "Audio Time (seconds)",
                0.0,
                manager.audio_duration,
                st.session_state.audio_time,
                step=0.1,
                help="Drag to scrub through the audio"
            )
            st.session_state.audio_time = current_time

            # Update current scene based on audio time
            update_current_scene_from_audio_time(manager, current_time)

    with col2:
        # Audio info
        if manager.audio_duration > 0:
            st.metric("Duration", f"{manager.audio_duration:.1f}s")
            st.metric("Scenes", manager.total_scenes)

    with col3:
        # Controls
        col_play, col_pause = st.columns(2)
        with col_play:
            if st.button("▶️ Play"):
                st.session_state.playing = True
        with col_pause:
            if st.button("⏸️ Pause"):
                st.session_state.playing = False

def update_current_scene_from_audio_time(manager: StoryNarrationManager, current_time: float):
    """Update the current scene based on audio time."""
    for i, scene in enumerate(manager.scenes_data):
        if scene.get('start_time', 0) <= current_time < scene.get('end_time', float('inf')):
            if st.session_state.current_scene != i:
                st.session_state.current_scene = i
                st.rerun()
            break

def show_scene_navigation(manager: StoryNarrationManager):
    """Show scene navigation controls."""

    st.markdown("### 🎬 Scene Navigation")

    col1, col2, col3, col4 = st.columns([1, 1, 1, 1])

    with col1:
        if st.button("⏮️ First Scene"):
            st.session_state.current_scene = 0
            st.rerun()

    with col2:
        if st.button("⬅️ Previous Scene"):
            if st.session_state.current_scene > 0:
                st.session_state.current_scene -= 1
                st.rerun()

    with col3:
        if st.button("Next Scene ➡️"):
            if st.session_state.current_scene < manager.total_scenes - 1:
                st.session_state.current_scene += 1
                st.rerun()

    with col4:
        if st.button("Last Scene ⏭️"):
            st.session_state.current_scene = manager.total_scenes - 1
            st.rerun()

    # Scene progress
    progress = manager.get_scene_progress()
    st.progress(progress)
    st.caption(f"Scene {st.session_state.current_scene + 1} of {manager.total_scenes}")

def show_current_scene(manager: StoryNarrationManager):
    """Show the current scene with image and description."""

    current_scene_data = manager.get_current_scene_data()

    if not current_scene_data:
        st.warning("No scene data available.")
        return

    st.markdown("### 🎭 Current Scene")

    # Scene container
    scene_class = "scene-display active" if current_scene_data else "scene-display"

    st.markdown(f'<div class="{scene_class}">', unsafe_allow_html=True)

    # Scene title
    st.markdown(f'<div class="scene-title">Scene {st.session_state.current_scene + 1}: {current_scene_data["scene_description"]}</div>', unsafe_allow_html=True)

    # Scene image
    col_img, col_info = st.columns([2, 1])

    with col_img:
        # Show beginning and end images if available
        if current_scene_data.get('beginning_image_path') and os.path.exists(current_scene_data['beginning_image_path']):
            st.image(current_scene_data['beginning_image_path'], use_column_width=True, caption="Scene Beginning")

        if current_scene_data.get('end_image_path') and os.path.exists(current_scene_data['end_image_path']):
            st.image(current_scene_data['end_image_path'], use_column_width=True, caption="Scene End")

    with col_info:
        # Scene information
        st.markdown("**Scene Details:**")

        # Timing
        timing = current_scene_data.get('timing', 'unknown')
        st.markdown(f'<span class="timing-badge">{timing.title()}</span>', unsafe_allow_html=True)

        # Key elements
        elements = current_scene_data.get('key_elements', [])
        if elements:
            st.markdown("**Key Elements:**")
            for element in elements[:5]:  # Show first 5 elements
                st.markdown(f"• {element}")

        # Characters
        characters = current_scene_data.get('character_descriptions', {})
        if characters:
            st.markdown("**Characters:**")
            for char_name in characters.keys():
                st.markdown(f'<span class="character-badge">{char_name}</span>', unsafe_allow_html=True)

        # Visual style
        visual_style = current_scene_data.get('visual_style', 'realistic')
        st.markdown(f"**Style:** {visual_style.title()}")

        # Mood
        mood = current_scene_data.get('mood', 'neutral')
        st.markdown(f"**Mood:** {mood.title()}")

    st.markdown('</div>', unsafe_allow_html=True)

def show_scene_gallery(manager: StoryNarrationManager):
    """Show a gallery of all scenes."""

    st.markdown("### 🖼️ Scene Gallery")

    if not manager.scenes_data:
        st.warning("No scenes available.")
        return

    # Create columns for scene thumbnails
    cols = st.columns(min(3, len(manager.scenes_data)))

    for i, scene_data in enumerate(manager.scenes_data):
        col_idx = i % len(cols)

        with cols[col_idx]:
            # Scene thumbnail
            if scene_data.get('beginning_image_path') and os.path.exists(scene_data['beginning_image_path']):
                st.image(scene_data['beginning_image_path'], use_column_width=True)

            # Scene info
            st.markdown(f"**Scene {i + 1}**")
            st.markdown(f"*{scene_data['scene_description'][:50]}...*")

            # Click to go to scene
            if st.button(f"Go to Scene {i + 1}", key=f"scene_{i}"):
                st.session_state.current_scene = i
                st.rerun()

def show_script_display(manager: StoryNarrationManager):
    """Show the drama script."""

    st.markdown("### 📝 Drama Script")

    if not manager.script_data:
        st.warning("No script data available.")
        return

    # Script display with expandable sections
    with st.expander("View Complete Script", expanded=False):
        for i, entry in enumerate(manager.script_data, 1):
            character = entry.get('character', 'UNKNOWN')
            line = entry.get('line', '')

            # Color code different characters
            if character == 'NARRATOR':
                st.markdown(f"**{i}. {character}:** {line}")
            else:
                st.markdown(f"**{i}. {character}:** {line}")

    # Current scene script (if we can determine which lines belong to current scene)
    current_scene_data = manager.get_current_scene_data()
    if current_scene_data:
        st.markdown("**Current Scene Script:**")

        # Estimate which script lines belong to current scene
        lines_per_scene = len(manager.script_data) // manager.total_scenes if manager.total_scenes > 0 else 0
        start_line = st.session_state.current_scene * lines_per_scene
        end_line = min(start_line + lines_per_scene, len(manager.script_data))

        for i in range(start_line, end_line):
            if i < len(manager.script_data):
                entry = manager.script_data[i]
                character = entry.get('character', 'UNKNOWN')
                line = entry.get('line', '')
                st.markdown(f"• **{character}:** {line}")

def main():
    """Main function for the story narration page."""
    create_story_narration_page()

if __name__ == "__main__":
    main()
