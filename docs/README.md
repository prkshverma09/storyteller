# StoryTeller Documentation

## Overview

StoryTeller is a Python application for creating and managing stories. It provides a RESTful API for story management with features like:

- Story creation, reading, updating, and deletion
- Story search functionality
- Tag-based organization
- Metadata support

## Architecture

The application follows a clean architecture pattern with the following layers:

- **Models**: Data models using Pydantic
- **Services**: Business logic layer
- **API**: FastAPI endpoints
- **Utils**: Utility functions and helpers

## API Endpoints

### Stories

- `POST /stories` - Create a new story
- `GET /stories` - Get all stories
- `GET /stories/{story_id}` - Get a specific story
- `PUT /stories/{story_id}` - Update a story
- `DELETE /stories/{story_id}` - Delete a story
- `GET /stories/search/{query}` - Search stories

### Health

- `GET /health` - Health check endpoint

## Development

### Running the Development Server

```bash
python scripts/dev_server.py
```

The API will be available at `http://localhost:8000`

### API Documentation

Once the server is running, visit:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## Testing

Run tests with:

```bash
pytest
```

## Configuration

The application uses environment variables for configuration. Copy `env.example` to `.env` and configure your settings.
