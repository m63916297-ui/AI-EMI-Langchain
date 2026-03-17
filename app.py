"""
AI Systems Assessment Platform
Multi-agent system using LangChain and Streamlit

For Streamlit Cloud deployment, use app.py as entry point
"""

import os
import sys

dir_path = os.path.dirname(os.path.realpath(__file__))
sys.path.insert(0, dir_path)

from app.ui.streamlit_app import main

if __name__ == "__main__":
    main()
