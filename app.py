"""
AI Systems Assessment Platform
Entry point for Streamlit
"""

import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.ui.streamlit_app import main

if __name__ == "__main__":
    main()
