"""
Main application entry point for StoryTeller.
"""

import os
import sys
from pathlib import Path

# Add src to Python path
src_path = Path(__file__).parent.parent
sys.path.insert(0, str(src_path))

from storyteller.config import load_config
from storyteller.utils.logger import setup_logging


def main():
    """Main application entry point."""
    # Load configuration
    config = load_config()

    # Setup logging
    setup_logging(config)

    print("StoryTeller application started!")
    print(f"Version: {config.get('version', '0.1.0')}")
    print(f"Debug mode: {config.get('debug', False)}")


if __name__ == "__main__":
    main()
