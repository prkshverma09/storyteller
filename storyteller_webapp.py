#!/usr/bin/env python3
"""
StoryTeller Web Application using Streamlit
A web interface for converting stories to audio dramas.
"""

import streamlit as st
import os
import sys
import time
import base64
from pathlib import Path

# Add the src directory to the Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

# Import StoryTeller functions
try:
    from storyteller.example import build_audio_drama, convert_story_to_drama_script, generate_story_images
except ImportError as e:
    st.error(f"Failed to import StoryTeller functions: {e}")
    st.stop()

# Page configuration
st.set_page_config(
    page_title="StoryTeller - AI Audio Drama Generator",
    page_icon="🎭",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
<style>
    .main-header {
        text-align: center;
        padding: 2rem 0;
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        color: white;
        border-radius: 10px;
        margin-bottom: 2rem;
    }
    .story-input {
        background-color: #f8f9fa;
        padding: 1rem;
        border-radius: 10px;
        border: 2px solid #e9ecef;
    }
    .success-box {
        background-color: #d4edda;
        border: 1px solid #c3e6cb;
        border-radius: 5px;
        padding: 1rem;
        margin: 1rem 0;
    }
    .error-box {
        background-color: #f8d7da;
        border: 1px solid #f5c6cb;
        border-radius: 5px;
        padding: 1rem;
        margin: 1rem 0;
    }
    .info-box {
        background-color: #d1ecf1;
        border: 1px solid #bee5eb;
        border-radius: 5px;
        padding: 1rem;
        margin: 1rem 0;
    }
</style>
""", unsafe_allow_html=True)

def check_api_keys():
    """Check if API keys are available."""
    google_key = os.getenv("GOOGLE_API_KEY")
    deepgram_key = os.getenv("DEEPGRAM_API_KEY")

    return google_key, deepgram_key

def get_audio_file_download_link(file_path, link_text="Download Audio"):
    """Generate a download link for audio files."""
    if os.path.exists(file_path):
        with open(file_path, "rb") as f:
            data = f.read()
        b64 = base64.b64encode(data).decode()
        href = f'<a href="data:audio/wav;base64,{b64}" download="{os.path.basename(file_path)}">{link_text}</a>'
        return href
    return None

def main():
    """Main Streamlit application."""

    # Check API keys
    google_key, deepgram_key = check_api_keys()

    # Header
    st.markdown("""
    <div class="main-header">
        <h1>🎭 StoryTeller</h1>
        <h3>AI-Powered Audio Drama Generator</h3>
        <p>Transform your stories into professional audio dramas using AI</p>
    </div>
    """, unsafe_allow_html=True)

    # Sidebar for example stories
    with st.sidebar:
        st.header("📚 Example Stories")
        example_stories = {
            "Fantasy Adventure": """
            Princess Luna was exploring the enchanted forest when she discovered a
            glowing crystal cave. "What magic is this?" she whispered. A wise old
            owl appeared and said, "This crystal holds the power to save your kingdom,
            but only if you prove yourself worthy." Luna knew her greatest adventure
            was about to begin.
            """,
            "Sci-Fi Mystery": """
            Commander Alex Vega was piloting her spaceship through an asteroid field
            when she received a distress signal. "Mayday, mayday! We're trapped in
            the gravity well!" The voice was familiar. It was her old friend Dr.
            Chen. Alex knew she had to act fast, but the asteroids were closing in
            around her ship.
            """,
            "Detective Story": """
            Detective Sarah Chen was investigating a mysterious case in the old library.
            Books were disappearing from the shelves every night, but the security cameras
            showed nothing. "This doesn't make sense," she muttered to herself. Suddenly,
            she heard a soft whisper from the shadows: "The books are not lost, Detective.
            They have simply chosen to return home."
            """
        }

        selected_example = st.selectbox("Choose an example:", list(example_stories.keys()))
        if st.button("Use Example Story"):
            st.session_state.story_text = example_stories[selected_example]
            st.rerun()

    # API Key Status
    if google_key and deepgram_key:
        st.success("✅ All API keys configured - Ready to generate audio dramas!")
    else:
        missing_keys = []
        if not google_key:
            missing_keys.append("Google API Key")
        if not deepgram_key:
            missing_keys.append("Deepgram API Key")
        st.error(f"❌ Missing API keys: {', '.join(missing_keys)}. Please set them in your environment.")

    # Main content area
    col1, col2 = st.columns([3, 1])

    with col1:
        st.subheader("📝 Enter Your Story")

        # Story input
        story_text = st.text_area(
            "Write your story here:",
            height=300,
            placeholder="Once upon a time, there was a brave knight named Sir Arthur...",
            value=st.session_state.get('story_text', ''),
            help="Enter any story text. The AI will convert it into a dramatic script with characters and dialogue."
        )

        # Generate button
        col_btn1, col_btn2, col_btn3, col_btn4 = st.columns([1, 1, 1, 1])

        with col_btn1:
            generate_audio = st.button("🎭 Generate Audio Drama", type="primary")

        with col_btn2:
            preview_script = st.button("📝 Preview Script")

        with col_btn3:
            generate_images = st.button("🎨 Generate Images")

        with col_btn4:
            generate_all = st.button("✨ Generate All", type="secondary")

        # Process generation
        if generate_audio:
            if not story_text.strip():
                st.error("Please enter a story first!")
            elif not google_key or not deepgram_key:
                st.error("API keys are required to generate audio dramas. Please set them in your environment.")
            else:
                with st.spinner("🎭 Converting your story to audio drama..."):
                    try:
                        # Create progress bar
                        progress_bar = st.progress(0)
                        status_text = st.empty()

                        # Step 1: Convert story to script
                        status_text.text("Step 1: Converting story to drama script...")
                        progress_bar.progress(25)

                        script = convert_story_to_drama_script(story_text)

                        if script:
                            progress_bar.progress(50)
                            status_text.text(f"Step 2: Generated {len(script)} script lines. Creating audio...")

                            # Show script preview
                            with st.expander("📝 Generated Drama Script", expanded=False):
                                for i, entry in enumerate(script, 1):
                                    st.write(f"**{i}. {entry['character']}:** {entry['line']}")

                            # Step 2: Generate audio
                            success = build_audio_drama(drama_script=script)

                            if success:
                                progress_bar.progress(100)
                                status_text.text("✅ Audio drama generated successfully!")

                                st.success("🎉 Your story has been converted to an audio drama!")

                                # Display generated script
                                with st.expander("📝 Generated Drama Script", expanded=True):
                                    for i, entry in enumerate(script, 1):
                                        st.write(f"**{i}. {entry['character']}:** {entry['line']}")

                                # Audio player
                                audio_file = "final_drama.wav"
                                if os.path.exists(audio_file):
                                    st.subheader("🎧 Your Audio Drama")

                                    # Play audio
                                    with open(audio_file, "rb") as f:
                                        audio_bytes = f.read()

                                    st.audio(audio_bytes, format="audio/wav")

                                    # Download link
                                    download_link = get_audio_file_download_link(audio_file, "📥 Download Audio Drama")
                                    if download_link:
                                        st.markdown(download_link, unsafe_allow_html=True)

                                    # File info
                                    file_size = os.path.getsize(audio_file) / (1024 * 1024)  # MB
                                    st.info(f"📁 File size: {file_size:.2f} MB")

                            else:
                                st.error("❌ Failed to generate audio. Please check your Deepgram API key.")
                        else:
                            st.error("❌ Failed to convert story to script. Please check your Google API key.")

                    except Exception as e:
                        st.error(f"❌ Error: {str(e)}")

                    finally:
                        progress_bar.empty()
                        status_text.empty()

        # Preview script only
        if preview_script:
            if not story_text.strip():
                st.error("Please enter a story first!")
            elif not google_key:
                st.error("Google API key is required to preview the script.")
            else:
                with st.spinner("📝 Converting story to script..."):
                    try:
                        script = convert_story_to_drama_script(story_text)

                        if script:
                            st.success(f"✅ Generated {len(script)} script lines!")

                            with st.expander("📝 Generated Drama Script", expanded=True):
                                for i, entry in enumerate(script, 1):
                                    st.write(f"**{i}. {entry['character']}:** {entry['line']}")

                            if deepgram_key:
                                if st.button("🎭 Generate Audio from This Script"):
                                    with st.spinner("🎵 Generating audio..."):
                                        success = build_audio_drama(drama_script=script)

                                        if success:
                                            st.success("🎉 Audio drama generated!")

                                            # Audio player
                                            audio_file = "final_drama.wav"
                                            if os.path.exists(audio_file):
                                                with open(audio_file, "rb") as f:
                                                    audio_bytes = f.read()
                                                st.audio(audio_bytes, format="audio/wav")

                                                download_link = get_audio_file_download_link(audio_file, "📥 Download Audio Drama")
                                                if download_link:
                                                    st.markdown(download_link, unsafe_allow_html=True)
                                        else:
                                            st.error("❌ Failed to generate audio.")
                            else:
                                st.warning("⚠️ Deepgram API key required to generate audio.")
                        else:
                            st.error("❌ Failed to convert story to script.")

                    except Exception as e:
                        st.error(f"❌ Error: {str(e)}")

        # Generate images only
        if generate_images:
            if not story_text.strip():
                st.error("Please enter a story first!")
            elif not google_key:
                st.error("Google API key is required to generate images.")
            else:
                with st.spinner("🎨 Generating story images..."):
                    try:
                        images = generate_story_images(story_text, max_images=5)
                        
                        if images:
                            st.success(f"✅ Generated {len(images)} story images!")
                            
                            # Display images
                            st.subheader("🎨 Generated Story Images")
                            
                            for i, image_data in enumerate(images, 1):
                                with st.expander(f"Scene {i}: {image_data['scene_description']}", expanded=True):
                                    col_img, col_info = st.columns([2, 1])
                                    
                                    with col_img:
                                        if os.path.exists(image_data['image_path']):
                                            st.image(image_data['image_path'], use_column_width=True)
                                    
                                    with col_info:
                                        st.write(f"**Timing:** {image_data['timing']}")
                                        st.write(f"**Key Elements:**")
                                        for element in image_data.get('key_elements', []):
                                            st.write(f"• {element}")
                                            
                                        # Download button for image
                                        download_link = get_audio_file_download_link(
                                            image_data['image_path'], 
                                            f"📥 Download Scene {i}"
                                        )
                                        if download_link:
                                            st.markdown(download_link, unsafe_allow_html=True)
                        else:
                            st.error("❌ Failed to generate images.")
                            
                    except Exception as e:
                        st.error(f"❌ Error generating images: {str(e)}")

        # Generate all (audio + images)
        if generate_all:
            if not story_text.strip():
                st.error("Please enter a story first!")
            elif not google_key or not deepgram_key:
                st.error("Both Google and Deepgram API keys are required.")
            else:
                with st.spinner("✨ Generating complete story experience..."):
                    try:
                        # Step 1: Generate images
                        st.info("Step 1: Generating story images...")
                        images = generate_story_images(story_text, max_images=5)
                        
                        # Step 2: Convert to script
                        st.info("Step 2: Converting story to drama script...")
                        script = convert_story_to_drama_script(story_text)
                        
                        if script:
                            # Step 3: Generate audio
                            st.info("Step 3: Generating audio drama...")
                            success = build_audio_drama(drama_script=script)
                            
                            if success and images:
                                st.success("🎉 Complete story experience generated!")
                                
                                # Display images
                                st.subheader("🎨 Story Images")
                                for i, image_data in enumerate(images, 1):
                                    with st.expander(f"Scene {i}: {image_data['scene_description']}", expanded=False):
                                        if os.path.exists(image_data['image_path']):
                                            st.image(image_data['image_path'], use_column_width=True)
                                
                                # Display script
                                with st.expander("📝 Generated Drama Script", expanded=False):
                                    for i, entry in enumerate(script, 1):
                                        st.write(f"**{i}. {entry['character']}:** {entry['line']}")
                                
                                # Audio player
                                audio_file = "final_drama.wav"
                                if os.path.exists(audio_file):
                                    st.subheader("🎧 Your Audio Drama")
                                    with open(audio_file, "rb") as f:
                                        audio_bytes = f.read()
                                    st.audio(audio_bytes, format="audio/wav")
                                    
                                    download_link = get_audio_file_download_link(audio_file, "📥 Download Audio Drama")
                                    if download_link:
                                        st.markdown(download_link, unsafe_allow_html=True)
                            else:
                                st.error("❌ Failed to generate complete experience.")
                        else:
                            st.error("❌ Failed to convert story to script.")
                            
                    except Exception as e:
                        st.error(f"❌ Error generating complete experience: {str(e)}")

    with col2:
        # Recent files
        if os.path.exists("final_drama.wav"):
            st.subheader("🎧 Recent Audio")

            file_time = os.path.getmtime("final_drama.wav")
            file_time_str = time.strftime("%Y-%m-%d %H:%M", time.localtime(file_time))

            st.info(f"📁 Last generated: {file_time_str}")

            if st.button("🔄 Play Last Audio"):
                with open("final_drama.wav", "rb") as f:
                    audio_bytes = f.read()
                st.audio(audio_bytes, format="audio/wav")

    # Footer
    st.markdown("---")
    st.markdown("""
    <div style="text-align: center; color: #666; padding: 2rem;">
        <p>🎭 StoryTeller - Powered by Google Gemini & Deepgram</p>
        <p>Transform your stories into professional audio dramas</p>
    </div>
    """, unsafe_allow_html=True)

if __name__ == "__main__":
    main()
