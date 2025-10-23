"""
API endpoints for StoryTeller.
"""

from typing import List
from fastapi import FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware

from ..models import Story, StoryCreate, StoryUpdate
from ..services import StoryService
from ..config import load_config


def create_app() -> FastAPI:
    """
    Create and configure the FastAPI application.

    Returns:
        Configured FastAPI app
    """
    app = FastAPI(
        title="StoryTeller API",
        description="A storytelling application API",
        version="0.1.0"
    )

    # Add CORS middleware
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Initialize services
    story_service = StoryService()

    @app.get("/")
    async def root():
        """Root endpoint."""
        return {"message": "Welcome to StoryTeller API"}

    @app.get("/health")
    async def health_check():
        """Health check endpoint."""
        return {"status": "healthy"}

    @app.post("/stories", response_model=Story, status_code=status.HTTP_201_CREATED)
    async def create_story(story_data: StoryCreate):
        """Create a new story."""
        return story_service.create_story(story_data)

    @app.get("/stories", response_model=List[Story])
    async def get_all_stories():
        """Get all stories."""
        return story_service.get_all_stories()

    @app.get("/stories/{story_id}", response_model=Story)
    async def get_story(story_id: str):
        """Get a story by ID."""
        story = story_service.get_story(story_id)
        if not story:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Story not found"
            )
        return story

    @app.put("/stories/{story_id}", response_model=Story)
    async def update_story(story_id: str, story_data: StoryUpdate):
        """Update a story."""
        story = story_service.update_story(story_id, story_data)
        if not story:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Story not found"
            )
        return story

    @app.delete("/stories/{story_id}", status_code=status.HTTP_204_NO_CONTENT)
    async def delete_story(story_id: str):
        """Delete a story."""
        if not story_service.delete_story(story_id):
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Story not found"
            )

    @app.get("/stories/search/{query}", response_model=List[Story])
    async def search_stories(query: str):
        """Search stories."""
        return story_service.search_stories(query)

    return app
