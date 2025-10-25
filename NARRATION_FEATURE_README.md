# 🎬 StoryTeller Immersive Narration Feature

## Overview

The StoryTeller Immersive Narration feature provides a complete audio-visual storytelling experience by combining:

- **AI-Generated Images**: Using Hailou AI (MiniMax) to create scene-specific images
- **Audio Drama**: Converting stories into professional audio dramas with multiple character voices
- **Synchronized Playback**: Coordinated display of images with audio narration
- **Interactive Navigation**: Scene-by-scene exploration with visual controls

## Features

### 🎨 Visual Storytelling
- **Scene Analysis**: AI automatically identifies key visual scenes from your story
- **Dual Images**: Each scene gets both "beginning" and "end" images showing progression
- **Character Consistency**: Maintains visual consistency across scenes
- **Style Coherence**: Preserves artistic style and mood throughout the story

### 🎵 Audio Drama
- **Character Voices**: Multiple AI voices for different characters
- **Narrator**: Professional narration for scene descriptions
- **Emotional Cues**: Voice modulation based on story context
- **High Quality**: Professional-grade audio output

### 🎬 Interactive Experience
- **Scene Navigation**: Jump between scenes with visual controls
- **Audio Controls**: Play, pause, and scrub through the audio
- **Progress Tracking**: Visual progress indicators
- **Script Display**: View the generated drama script
- **Scene Gallery**: Thumbnail view of all scenes

## How to Use

### 1. Generate Complete Story Experience

1. **Enter Your Story**: Type or paste your story text
2. **Click "🎬 View Narration"**: This will automatically:
   - Generate story images using Hailou AI
   - Convert story to drama script
   - Create audio drama with character voices
   - Set up synchronized playback

### 2. Navigate the Narration

- **Audio Controls**: Use the audio player to control playback
- **Scene Navigation**: Use the navigation buttons to jump between scenes
- **Scene Gallery**: Click on scene thumbnails to jump to specific scenes
- **Script View**: Expand the script section to see the generated dialogue

### 3. Experience the Story

- **Play Audio**: Start the audio drama
- **Watch Images**: Images automatically display based on the current scene
- **Follow Script**: Read along with the generated script
- **Navigate Freely**: Jump to any scene at any time

## Technical Implementation

### Image Generation Pipeline
```python
# 1. Story Analysis
scenes = generator.analyze_story_for_images(story_text, max_images=5)

# 2. Scene Processing
for scene in scenes:
    # Generate beginning image
    beginning_image = generator.generate_image_with_hailou(
        scene['beginning_prompt'], scene, scene_index, "beginning"
    )

    # Generate end image
    end_image = generator.generate_image_with_hailou(
        scene['end_prompt'], scene, scene_index, "end"
    )
```

### Audio Generation Pipeline
```python
# 1. Script Conversion
script = convert_story_to_drama_script(story_text)

# 2. Character Voice Mapping
characters = identify_characters(script)
voice_map = create_intelligent_voice_map(characters)

# 3. Audio Synthesis
audio_drama = build_audio_drama(drama_script=script)
```

### Synchronization Logic
```python
# Scene timing calculation
audio_duration = analyze_audio_duration()
time_per_scene = audio_duration / total_scenes

for i, scene in enumerate(scenes):
    scene['start_time'] = i * time_per_scene
    scene['end_time'] = (i + 1) * time_per_scene
```

## API Requirements

### Required API Keys
- **Google API Key**: For Gemini AI (story analysis and script generation)
- **Deepgram API Key**: For text-to-speech (character voices)
- **MiniMax API Key**: For Hailou AI image generation

### Environment Setup
```bash
# Set in .env file or environment variables
GOOGLE_API_KEY=your_google_api_key
DEEPGRAM_API_KEY=your_deepgram_api_key
MINIMAX_API_KEY=your_minimax_api_key
```

## File Structure

```
StoryTeller/
├── storyteller_webapp.py          # Main web application
├── story_narration_page.py        # Standalone narration page
├── test_narration_integration.py  # Integration tests
├── src/storyteller/
│   ├── image_generator.py         # Image generation logic
│   └── example.py                 # Audio drama generation
├── story_images/                  # Generated scene images
└── final_drama.wav               # Generated audio drama
```

## Usage Examples

### Basic Usage
```python
# Generate complete story experience
story_text = "Your story here..."
show_story_narration(story_text)
```

### Advanced Configuration
```python
# Customize image generation
generator = StoryImageGenerator()
scenes = generator.generate_story_images(
    story_text,
    max_images=8,  # More scenes
    image_quality="high"
)

# Customize audio generation
script = convert_story_to_drama_script(story_text)
audio_drama = build_audio_drama(drama_script=script)
```

## Troubleshooting

### Common Issues

1. **No Images Generated**
   - Check MiniMax API key
   - Verify internet connection
   - Check API quota limits

2. **No Audio Generated**
   - Check Deepgram API key
   - Verify Google API key for script generation
   - Check audio file permissions

3. **Synchronization Issues**
   - Ensure audio file exists
   - Check scene data integrity
   - Verify timing calculations

### Debug Mode
```python
# Enable debug logging
import logging
logging.basicConfig(level=logging.DEBUG)
```

## Performance Considerations

- **Image Generation**: ~10-30 seconds per scene
- **Audio Generation**: ~30-60 seconds for full story
- **Memory Usage**: ~100-200MB for typical story
- **Storage**: ~5-20MB per story (images + audio)

## Future Enhancements

- **Real-time Synchronization**: Automatic scene switching based on audio time
- **Character Consistency**: Advanced character reference system
- **Custom Voices**: User-defined character voices
- **Export Options**: Video generation, PDF storybooks
- **Collaborative Features**: Multi-user story creation

## Contributing

To contribute to the narration feature:

1. Fork the repository
2. Create a feature branch
3. Implement your changes
4. Add tests
5. Submit a pull request

## Support

For issues or questions about the narration feature:

1. Check the troubleshooting section
2. Review API documentation
3. Test with the integration test script
4. Create an issue with detailed logs

---

**Enjoy creating immersive storytelling experiences with StoryTeller! 🎬✨**
