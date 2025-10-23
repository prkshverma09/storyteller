#!/usr/bin/env python3
"""
Development server script for StoryTeller API.
"""

import uvicorn
from storyteller.api import create_app

if __name__ == "__main__":
    app = create_app()
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
