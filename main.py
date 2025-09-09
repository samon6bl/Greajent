#!/usr/bin/env python3
"""Main entry point for the AI Dialogue Agent."""

import sys
from pathlib import Path

# Add src directory to Python path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from src.ui.streamlit_app import main as streamlit_main

if __name__ == "__main__":
    streamlit_main()
