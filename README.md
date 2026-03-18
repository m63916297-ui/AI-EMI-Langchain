# AI Systems Assessment Platform

Streamlit application for visualizing modules and tasks from the technical assessment document.

## Quick Start

```bash
cd Agent-EMI
pip install -r requirements.txt
streamlit run app.py
```

The application will open at `http://localhost:8501`.

## Project Structure

```
Agent-EMI/
├── app.py                   # Main entry point for Streamlit
├── main.py                 # Alternative entry point
├── requirements.txt         # Python dependencies
├── .env.example            # Environment variables template
├── task.txt                # Original technical assessment document
├── README.md               # This file
└── app/
    ├── __init__.py
    ├── config.py           # Application configuration
    ├── data/
    │   ├── __init__.py
    │   └── modules.py      # Module data and demo functions
    └── ui/
        ├── __init__.py
        └── streamlit_app.py # Streamlit UI components
```

## Features

- **3 Complete Modules** with full task content from task.txt
- **Interactive Demos**:
  - Message Classification - Classify business messages into categories
  - RAG Q&A System - Ask questions about company policies
  - Technical Design Review - Review system designs for production
- **Demo Mode** - Works without API key
- **All in English**

## Modules Overview

### Module 1: Message Classification Using an LLM
- Task 1: Prompt Design
- Task 2: Classification Function (Simulated)
- Task 3: Examples

### Module 2: Mini RAG System
- Task 1: Implementation
- Task 2: Explanation

### Module 3: Technical Design Review: Anomaly Detection System
- Task 1: Structured Technical Review
- Task 2: Improved System Design
- Task 3: Evaluation & Validation Strategy
- Task 4: Corrected Technical Summary

## Navigation

The app sidebar provides navigation to:
- Home - Overview of all modules
- Modules Overview - Detailed view of all modules
- Module 1: Classification - Message classification demo
- Module 2: RAG System - Q&A demo
- Module 3: Design Review - System review demo

Each module page has three tabs:
- **Tasks** - List of tasks in the module
- **Demo** - Interactive demo for that module
- **Details** - Full content, code, and examples for each task

## Deployment

### Local Deployment
```bash
pip install -r requirements.txt
streamlit run app.py
```

### Streamlit Cloud Deployment
1. Push your code to a GitHub repository
2. Go to [Streamlit Cloud](https://share.streamlit.io)
3. Connect your GitHub account
4. Select your repository
5. Set the main file path to: `app.py`
6. Click "Deploy"

### Environment Variables (Optional)

For full LLM integration, create a `.env` file:
```bash
cp .env.example .env
# Edit .env and add your OpenAI API key
OPENAI_API_KEY=your-api-key-here
```

## Requirements

- Python 3.9 or higher
- Streamlit 1.28 or higher

## License

MIT
