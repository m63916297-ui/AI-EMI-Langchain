"""
Application Configuration
"""

import os
from enum import Enum
from typing import Optional


class AgentRole(str, Enum):
    """Agent roles enumeration."""

    ORCHESTRATOR = "orchestrator"
    CLASSIFIER = "classifier"
    RAG_SPECIALIST = "rag_specialist"
    REVIEWER = "reviewer"


class AppConfig:
    """Application configuration."""

    def __init__(
        self,
        openai_api_key: Optional[str] = None,
        model_name: str = "gpt-4",
        temperature: float = 0.7,
        streamlit_port: int = 8501,
    ):
        self.openai_api_key = openai_api_key or os.environ.get("OPENAI_API_KEY")
        self.model_name = model_name or os.environ.get("OPENAI_MODEL", "gpt-4")
        self.temperature = temperature or float(os.environ.get("TEMPERATURE", "0.7"))
        self.streamlit_port = streamlit_port or int(
            os.environ.get("STREAMLIT_SERVER_PORT", "8501")
        )


def get_config() -> AppConfig:
    """Get application configuration from environment."""
    return AppConfig()


def is_api_configured() -> bool:
    """Check if OpenAI API key is configured."""
    return bool(os.environ.get("OPENAI_API_KEY"))


def get_api_key() -> Optional[str]:
    """Get OpenAI API key from environment."""
    return os.environ.get("OPENAI_API_KEY")
