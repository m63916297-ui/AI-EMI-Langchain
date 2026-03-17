"""
AI Systems Assessment Platform
Multi-agent system using LangChain and Streamlit
"""

__version__ = "1.0.0"

from app.agents.factory import AgentFactory, AgentManager
from app.ui.streamlit_app import main

__all__ = ["AgentFactory", "AgentManager", "main"]
