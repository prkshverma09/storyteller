"""
Business logic services for StoryTeller.
"""

from typing import List, Optional
from datetime import datetime
import uuid

from ..models import Story, StoryCreate, StoryUpdate


class StoryService:
    """Service for managing stories."""

    def __init__(self):
        """Initialize the story service."""
        self._stories: List[Story] = []

    def create_story(self, story_data: StoryCreate) -> Story:
        """
        Create a new story.

        Args:
            story_data: Story creation data

        Returns:
            Created story
        """
        story = Story(
            id=str(uuid.uuid4()),
            title=story_data.title,
            content=story_data.content,
            author=story_data.author,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow(),
            tags=story_data.tags,
            metadata=story_data.metadata
        )

        self._stories.append(story)
        return story

    def get_story(self, story_id: str) -> Optional[Story]:
        """
        Get a story by ID.

        Args:
            story_id: Story ID

        Returns:
            Story if found, None otherwise
        """
        for story in self._stories:
            if story.id == story_id:
                return story
        return None

    def get_all_stories(self) -> List[Story]:
        """
        Get all stories.

        Returns:
            List of all stories
        """
        return self._stories.copy()

    def update_story(self, story_id: str, story_data: StoryUpdate) -> Optional[Story]:
        """
        Update a story.

        Args:
            story_id: Story ID
            story_data: Story update data

        Returns:
            Updated story if found, None otherwise
        """
        for i, story in enumerate(self._stories):
            if story.id == story_id:
                update_data = story_data.dict(exclude_unset=True)
                updated_story = story.copy(update=update_data)
                updated_story.updated_at = datetime.utcnow()
                self._stories[i] = updated_story
                return updated_story
        return None

    def delete_story(self, story_id: str) -> bool:
        """
        Delete a story.

        Args:
            story_id: Story ID

        Returns:
            True if deleted, False if not found
        """
        for i, story in enumerate(self._stories):
            if story.id == story_id:
                del self._stories[i]
                return True
        return False

    def search_stories(self, query: str) -> List[Story]:
        """
        Search stories by title or content.

        Args:
            query: Search query

        Returns:
            List of matching stories
        """
        query_lower = query.lower()
        matching_stories = []

        for story in self._stories:
            if (query_lower in story.title.lower() or
                query_lower in story.content.lower()):
                matching_stories.append(story)

        return matching_stories
