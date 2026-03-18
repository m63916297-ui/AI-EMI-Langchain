"""
AI Systems Assessment Platform
Entry point for Streamlit Cloud
"""

import os
import sys

dir_path = os.path.dirname(os.path.realpath(__file__))
sys.path.insert(0, dir_path)

from app.ui.streamlit_app import main

if __name__ == "__main__":
    main()
