# 🎭 StoryTeller Web Application

A beautiful web interface for converting stories into professional audio dramas using AI.

## ✨ Features

- **🎨 Beautiful Web Interface**: Modern, responsive design built with Streamlit
- **📝 Story Input**: Easy-to-use text area for entering your stories
- **🤖 AI Story Conversion**: Google Gemini converts stories to dramatic scripts
- **🎤 Professional Audio**: Deepgram generates high-quality voice audio
- **🎧 Audio Player**: Built-in audio player with download functionality
- **📊 Progress Tracking**: Real-time progress indicators and status updates
- **📚 Example Stories**: Pre-loaded example stories to get you started
- **⚙️ Voice Settings**: Customizable voice options for different characters

## 🚀 Quick Start

### Method 1: Using the Launcher (Recommended)

```bash
cd /Users/paverma/StoryTeller
source venv/bin/activate
python run_webapp.py
```

### Method 2: Direct Streamlit Command

```bash
cd /Users/paverma/StoryTeller
source venv/bin/activate
streamlit run storyteller_webapp.py
```

### Method 3: With Custom Port

```bash
cd /Users/paverma/StoryTeller
source venv/bin/activate
streamlit run storyteller_webapp.py --server.port 8080
```

## 🌐 Accessing the Web Application

Once started, the application will be available at:
- **Local URL**: http://localhost:8501
- **Network URL**: http://your-ip:8501 (for access from other devices)

## 📋 Prerequisites

1. **Python Environment**: Virtual environment with dependencies installed
2. **API Keys**: Google API key and Deepgram API key
3. **Internet Connection**: Required for AI processing

### Setting Up API Keys

1. **Google API Key** (for story conversion):
   - Visit: https://makersuite.google.com/app/apikey
   - Create a new API key
   - Set environment variable: `export GOOGLE_API_KEY='your-key-here'`

2. **Deepgram API Key** (for audio generation):
   - Visit: https://console.deepgram.com/
   - Create a new API key
   - Set environment variable: `export DEEPGRAM_API_KEY='your-key-here'`

## 🎯 How to Use

### 1. **Enter Your Story**
- Type or paste your story text in the main text area
- Use the example stories from the sidebar for inspiration
- Stories can be any length or genre

### 2. **Generate Audio Drama**
- Click "🎭 Generate Audio Drama" to start the process
- Watch the progress bar as your story is processed
- The AI will convert your story to a dramatic script
- Audio files will be generated for each character

### 3. **Preview Script** (Optional)
- Click "📝 Preview Script" to see the generated drama script
- Review character assignments and dialogue
- Generate audio from the previewed script

### 4. **Listen and Download**
- Use the built-in audio player to listen to your drama
- Download the complete audio file
- Share your audio drama with others

## 🎨 Interface Overview

### Main Features

- **📝 Story Input Area**: Large text area for entering stories
- **🎭 Generate Button**: Primary button to create audio dramas
- **📝 Preview Button**: Preview the generated script before audio
- **🎧 Audio Player**: Built-in player with download option
- **📊 Progress Indicators**: Real-time status updates

### Sidebar Features

- **⚙️ Configuration**: Voice settings and options
- **🔑 API Key Status**: Shows which API keys are available
- **📚 Example Stories**: Pre-loaded stories to try
- **🎧 Recent Audio**: Access to previously generated audio

## 🎤 Voice Settings

### Available Voices

- **Narrator Voice**: `aura-asteria-en` (default) or `aura-luna-en`
- **Character Voice**: `aura-luna-en` (default) or `aura-asteria-en`

### Voice Characteristics

- **aura-asteria-en**: Professional, clear narration voice
- **aura-luna-en**: Warm, expressive character voice

## 📁 Generated Files

The web application creates the following files:

- **`final_drama.wav`**: Complete audio drama (playable in browser)
- **`audio_segments/`**: Individual audio files for each line
- **Temporary files**: Automatically cleaned up

## 🔧 Troubleshooting

### Common Issues

1. **"API Key Missing" Error**
   - Ensure environment variables are set correctly
   - Restart the terminal/application after setting keys
   - Check the sidebar for API key status

2. **"Failed to Generate Audio" Error**
   - Check your Deepgram API key
   - Ensure you have sufficient API credits
   - Try with a shorter story first

3. **"Failed to Convert Story" Error**
   - Check your Google API key
   - Ensure the story text is not empty
   - Try with a simpler story

4. **Web Application Won't Start**
   - Ensure virtual environment is activated
   - Check that all dependencies are installed
   - Try running: `pip install -r requirements.txt`

5. **Audio Player Not Working**
   - Check browser compatibility (Chrome/Firefox recommended)
   - Ensure audio files were generated successfully
   - Try refreshing the page

### Performance Tips

- **Shorter Stories**: Start with stories under 500 words
- **Simple Characters**: Use clear character names
- **Good Internet**: Ensure stable internet connection
- **Browser**: Use modern browsers (Chrome, Firefox, Safari)

## 🌟 Example Stories

The application includes several example stories:

1. **Fantasy Adventure**: Princess Luna's magical quest
2. **Sci-Fi Mystery**: Commander Alex's space rescue mission
3. **Detective Story**: Detective Sarah's library investigation

## 🔄 Workflow

```
Story Text → AI Script Conversion → Character Assignment → Audio Generation → Final Drama
     ↓              ↓                      ↓                    ↓              ↓
   Input        Google Gemini         Voice Mapping        Deepgram TTS    Audio Player
```

## 📱 Mobile Support

The web application is responsive and works on:
- **Desktop**: Full-featured experience
- **Tablet**: Optimized layout
- **Mobile**: Touch-friendly interface

## 🎉 Success Tips

1. **Clear Characters**: Use distinct character names
2. **Dialogue**: Include conversations between characters
3. **Descriptions**: Add scene descriptions for the narrator
4. **Length**: Start with 200-500 word stories
5. **Genres**: Try different story types (adventure, mystery, fantasy)

## 🆘 Support

If you encounter issues:

1. Check the troubleshooting section above
2. Verify API keys are set correctly
3. Try with example stories first
4. Check the terminal for error messages
5. Ensure all dependencies are installed

## 🎭 Enjoy Your Audio Dramas!

Transform your stories into professional audio dramas with StoryTeller's web interface. Perfect for:
- **Content Creators**: Podcasts, audiobooks, stories
- **Educators**: Interactive learning materials
- **Writers**: Audio versions of stories
- **Anyone**: Who loves storytelling and audio content

---

**Built with ❤️ using Streamlit, Google Gemini, and Deepgram**
