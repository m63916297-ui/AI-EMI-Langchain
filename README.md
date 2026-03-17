# AI Systems Assessment Platform

Multi-agent system using LangChain and Streamlit for visualizing modules and tasks from the technical assessment.

## Architecture

```
Agent-EMI/
├── app/
│   ├── agents/          # Multi-agent system
│   │   ├── factory.py   # Agent factory and manager
│   │   └── tools.py     # Agent tools
│   ├── data/            # Module/task data
│   │   └── modules.py   # Data models
│   ├── ui/              # Streamlit UI
│   │   └── streamlit_app.py
│   └── config.py        # Configuration
├── app.py               # Entry point for Streamlit Cloud
├── main.py              # Entry point for local development
├── requirements.txt    # Dependencies
└── .env.example        # Environment variables
```

## Installation (Local Development)

1. Create a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Configure environment (optional for demo mode):
```bash
cp .env.example .env
# Edit .env and add your OpenAI API key
```

4. Run locally:
```bash
streamlit run main.py
# Or use app.py: streamlit run app.py
```

The application will open at `http://localhost:8501`.

## Deployment to Streamlit Cloud

### Option 1: GitHub Repository

1. Push your code to a GitHub repository
2. Go to [Streamlit Cloud](https://share.streamlit.io)
3. Connect your GitHub account
4. Select your repository and branch
5. Set the main file path to: `app.py`
6. Click "Deploy"

### Option 2: Environment Variables

After deployment, you can set secrets in Streamlit Cloud:

1. Go to your app settings
2. Click on "Secrets"
3. Add your OpenAI API key:
```toml
OPENAI_API_KEY = "your-api-key-here"
```

## Features

- **Multi-Agent System**: Orchestrator, Classifier, RAG Specialist, and Reviewer agents
- **Module Visualization**: View all 3 modules and their tasks
- **Interactive Demos**:
  - Message Classification: Classify business messages
  - RAG Q&A: Ask questions about company policies
  - Technical Review: Review system designs
- **Task Details**: View code and content for each task
- **API Key Optional**: Works in demo mode without API key

## Modules

### Module 1: Message Classification Using an LLM
- Task 1: Prompt Design
- Task 2: Classification Function (Simulated)
- Task 3: Examples

### Module 2: Mini RAG System (No External Files)
- Task 1: Implementation
- Task 2: Explanation

### Module 3: Technical Design Review: Anomaly Detection System
- Task 1: Structured Technical Review
- Task 2: Improved System Design
- Task 3: Evaluation & Validation Strategy
- Task 4: Corrected Technical Summary

## API Configuration

The application works in two modes:

### Demo Mode (No API Key)
- All demos work using simulated responses
- Classification, RAG, and Review features available
- Limited to predefined responses

### Full Mode (With OpenAI API Key)
1. Get an API key from [OpenAI](https://platform.openai.com/api-keys)
2. Add it to `.env` locally or as a secret in Streamlit Cloud
3. Full LLM-powered features enabled

## Requirements

- Python 3.9+
- Streamlit 1.28+
- LangChain 0.1.0+
- OpenAI API key (optional for demo mode)
