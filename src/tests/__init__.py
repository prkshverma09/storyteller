"""
Test files for StoryTeller.
"""

import pytest
from datetime import datetime

from storyteller.models import Story, StoryCreate, StoryUpdate
from storyteller.services import StoryService


class TestStoryModel:
    """Test story model."""

    def test_story_creation(self):
        """Test story creation."""
        story = Story(
            title="Test Story",
            content="This is a test story.",
            author="Test Author"
        )

        assert story.title == "Test Story"
        assert story.content == "This is a test story."
        assert story.author == "Test Author"
        assert story.created_at is None
        assert story.tags == []
        assert story.metadata == {}

    def test_story_with_tags_and_metadata(self):
        """Test story with tags and metadata."""
        story = Story(
            title="Test Story",
            content="This is a test story.",
            author="Test Author",
            tags=["fiction", "adventure"],
            metadata={"genre": "fantasy", "rating": 5}
        )

        assert story.tags == ["fiction", "adventure"]
        assert story.metadata == {"genre": "fantasy", "rating": 5}


class TestStoryService:
    """Test story service."""

    @pytest.fixture
    def story_service(self):
        """Create a story service instance."""
        return StoryService()

    @pytest.fixture
    def sample_story_data(self):
        """Create sample story data."""
        return StoryCreate(
            title="Test Story",
            content="This is a test story.",
            author="Test Author",
            tags=["fiction"],
            metadata={"genre": "fantasy"}
        )

    def test_create_story(self, story_service, sample_story_data):
        """Test story creation."""
        story = story_service.create_story(sample_story_data)

        assert story.title == "Test Story"
        assert story.content == "This is a test story."
        assert story.author == "Test Author"
        assert story.id is not None
        assert story.created_at is not None
        assert story.updated_at is not None

    def test_get_story(self, story_service, sample_story_data):
        """Test getting a story."""
        created_story = story_service.create_story(sample_story_data)
        retrieved_story = story_service.get_story(created_story.id)

        assert retrieved_story is not None
        assert retrieved_story.id == created_story.id
        assert retrieved_story.title == created_story.title

    def test_get_nonexistent_story(self, story_service):
        """Test getting a nonexistent story."""
        story = story_service.get_story("nonexistent-id")
        assert story is None

    def test_update_story(self, story_service, sample_story_data):
        """Test story update."""
        created_story = story_service.create_story(sample_story_data)

        update_data = StoryUpdate(title="Updated Title")
        updated_story = story_service.update_story(created_story.id, update_data)

        assert updated_story is not None
        assert updated_story.title == "Updated Title"
        assert updated_story.content == created_story.content
        assert updated_story.updated_at > created_story.updated_at

    def test_delete_story(self, story_service, sample_story_data):
        """Test story deletion."""
        created_story = story_service.create_story(sample_story_data)

        result = story_service.delete_story(created_story.id)
        assert result is True

        deleted_story = story_service.get_story(created_story.id)
        assert deleted_story is None

    def test_search_stories(self, story_service, sample_story_data):
        """Test story search."""
        story_service.create_story(sample_story_data)

        # Search by title
        results = story_service.search_stories("Test")
        assert len(results) == 1
        assert results[0].title == "Test Story"

        # Search by content
        results = story_service.search_stories("test story")
        assert len(results) == 1

        # Search for nonexistent content
        results = story_service.search_stories("nonexistent")
        assert len(results) == 0
