"""
AI Systems Assessment Platform - Streamlit UI
Multi-agent system for visualizing modules and tasks
"""

import os
import sys

dir_path = os.path.dirname(os.path.dirname(os.path.realpath(__file__)))
sys.path.insert(0, dir_path)

import streamlit as st
from typing import Dict, Any, Optional

from app.data.modules import ModuleData
from app.agents.tools import (
    simulate_classification,
    answer_with_rag,
    review_system_design,
)
from app.config import is_api_configured


def render_module_card(module: Dict[str, Any]) -> None:
    """Render a module as an expandable card."""
    with st.expander(f"📚 {module['title']}", expanded=False):
        st.markdown(f"**Description:** {module['description']}")
        st.markdown(f"**Tasks:** {module['task_count']}")

        st.markdown("### Tasks:")
        for task in module.get("tasks", []):
            st.markdown(f"- **{task['title']}**")


def render_task_detail(module_id: str, task_id: str) -> None:
    """Render detailed view of a specific task."""
    result = ModuleData.get_task(module_id, task_id)

    if not result:
        st.error(f"Task {task_id} not found in module {module_id}")
        return

    st.subheader(result["title"])
    st.markdown(f"**{result['module_title']}**")
    st.markdown("---")

    st.markdown("### 📝 Description")
    st.markdown(result["description"])

    if result.get("content"):
        st.markdown("### 📄 Content")
        st.info(result["content"])

    if result.get("code"):
        st.markdown("### 💻 Code")
        st.code(result["code"], language="python")

    if result.get("examples"):
        st.markdown("### 📋 Examples")
        for i, example in enumerate(result["examples"]):
            with st.expander(f"Example {i + 1}: {example.get('channel', 'N/A')}"):
                st.markdown(f"**Channel:** {example.get('channel')}")
                st.markdown(f"**Message:** _{example.get('message')}_")
                st.markdown("**Output:**")
                st.json(example.get("output", {}))
                st.markdown(f"**Rationale:** {example.get('rationale')}")


def render_classification_demo() -> None:
    """Render message classification demonstration."""
    st.markdown("### 📧 Message Classification Demo")

    col1, col2 = st.columns([2, 1])
    with col1:
        message = st.text_area(
            "Message to classify:",
            height=100,
            placeholder="Enter a message to classify...",
        )
    with col2:
        channel = st.selectbox("Channel:", ["email", "whatsapp", "web_form"])

    st.markdown("#### Try with example messages:")
    example_cols = st.columns(3)
    examples = [
        (
            "Quote Request",
            "Can you send me a quote for 500 units of your product?",
            "email",
        ),
        (
            "Technical Issue",
            "I can't log into my account, it keeps showing an error",
            "whatsapp",
        ),
        (
            "Spam",
            "CONGRATULATIONS! You've won a FREE iPhone! Click here now!!!",
            "web_form",
        ),
    ]

    for i, (label, msg, ch) in enumerate(examples):
        if example_cols[i].button(label, key=f"ex_class_{i}"):
            message = msg
            channel = ch
            st.rerun()

    if st.button("Classify Message", key="classify_btn"):
        if message:
            with st.spinner("Classifying..."):
                try:
                    result = simulate_classification.invoke(
                        {"message": message, "channel": channel}
                    )

                    st.markdown("### Classification Result")

                    col1, col2, col3 = st.columns(3)
                    with col1:
                        st.metric("Category", result.get("category", "N/A"))
                    with col2:
                        st.metric(
                            "Confidence", f"{result.get('confidence', 0) * 100:.0f}%"
                        )
                    with col3:
                        needs_review = result.get("needs_human_review", False)
                        st.metric(
                            "Human Review",
                            "✅ Required" if needs_review else "❌ Not Required",
                        )

                    st.markdown(f"**Reasoning:** {result.get('reasoning', 'N/A')}")

                    if result.get("alternative_category"):
                        st.markdown(
                            f"**Alternative Category:** {result['alternative_category']}"
                        )
                except Exception as e:
                    st.error(f"Error: {str(e)}")
        else:
            st.warning("Please enter a message to classify.")


def render_rag_demo() -> None:
    """Render RAG system demonstration."""
    st.markdown("### 📚 RAG System Demo")

    question = st.text_input(
        "Ask a question about company policies:",
        placeholder="e.g., When is support available?",
    )

    st.markdown("#### Try these questions:")
    cols = st.columns(3)
    examples = [
        "When is support available?",
        "How long does it take to get a quote?",
        "Can I sign a contract without approval?",
    ]

    for i, eq in enumerate(examples):
        if cols[i].button(eq, key=f"rag_q_{i}"):
            question = eq
            st.rerun()

    if question:
        with st.spinner("Retrieving and generating answer..."):
            try:
                result = answer_with_rag.invoke({"question": question})

                st.markdown("### Answer")
                st.success(result.get("answer", "No answer found"))

                if result.get("sources"):
                    st.markdown("### Sources")
                    for source in result["sources"]:
                        st.code(source)
            except Exception as e:
                st.error(f"Error: {str(e)}")


def render_review_demo() -> None:
    """Render system design review demonstration."""
    st.markdown("### 🔍 Technical Design Review Demo")

    default_desc = "The anomaly detection system uses machine learning models to monitor operational data in real time. It learns normal behavior patterns and automatically detects anomalies with high accuracy and minimal false positives. The system is scalable, requires little human intervention, and can be deployed across multiple operational domains."

    system_desc = st.text_area(
        "System description to review:", height=120, value=default_desc
    )

    focus = st.selectbox(
        "Focus area (optional):",
        ["None", "metrics", "deployment", "data_quality", "monitoring"],
    )

    if st.button("Review Design", key="review_btn"):
        with st.spinner("Analyzing design..."):
            try:
                focus_val = None if focus == "None" else focus
                result = review_system_design.invoke(
                    {"system_description": system_desc, "focus_area": focus_val}
                )

                st.markdown("### Review Results")

                st.markdown("#### ⚠️ Concerns")
                for concern in result.get("concerns", []):
                    st.markdown(f"- {concern}")

                st.markdown("#### ✅ Recommendations")
                for rec in result.get("recommendations", []):
                    st.markdown(f"- {rec}")

                st.markdown("### Overall Assessment")
                st.error(result.get("overall_assessment", "N/A"))
            except Exception as e:
                st.error(f"Error: {str(e)}")


def render_home() -> None:
    """Render home page."""
    st.header("Welcome to AI Systems Assessment")

    st.markdown("### Available Modules")

    modules = ModuleData.get_all_modules()
    for module in modules:
        render_module_card(module)

    st.markdown("---")
    st.markdown("### Quick Actions")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown("#### 📧 Message Classification")
        st.caption("Classify business messages into categories")
        if st.button("Try Classification Demo", key="home_classify"):
            st.session_state["page"] = "Module 1: Classification"
            st.rerun()

    with col2:
        st.markdown("#### 📚 RAG Q&A")
        st.caption("Ask questions about company policies")
        if st.button("Try RAG Demo", key="home_rag"):
            st.session_state["page"] = "Module 2: RAG System"
            st.rerun()

    with col3:
        st.markdown("#### 🔍 Design Review")
        st.caption("Review system designs for production")
        if st.button("Try Review Demo", key="home_review"):
            st.session_state["page"] = "Module 3: Design Review"
            st.rerun()


def render_modules_overview() -> None:
    """Render modules overview page."""
    st.header("Modules Overview")

    modules = ModuleData.get_all_modules()

    col1, col2, col3 = st.columns(3)
    col1.metric("Total Modules", len(modules))
    col2.metric("Total Tasks", sum(m["task_count"] for m in modules))
    col3.metric("Status", "✅ Active")

    st.markdown("---")

    for module in modules:
        render_module_card(module)
        st.markdown("---")


def render_module_classification() -> None:
    """Render Module 1 page."""
    st.header("Module 1: Message Classification Using an LLM")

    module = ModuleData.get_module("module_1")
    if module:
        st.markdown(f"**{module['description']}**")

    tabs = st.tabs(["📋 Tasks", "🎯 Demo", "📄 Details"])

    with tabs[0]:
        st.markdown("### Tasks Overview")
        for task in module.get("tasks", []):
            with st.expander(f"📝 {task['title']}"):
                st.markdown(task["description"])

    with tabs[1]:
        render_classification_demo()

    with tabs[2]:
        task_id = st.selectbox(
            "Select task:",
            ["task_1_1", "task_1_2", "task_1_3"],
            format_func=lambda x: f"Task {x.split('_')[1]}.{x.split('_')[2]}",
        )
        render_task_detail("module_1", task_id)


def render_module_rag() -> None:
    """Render Module 2 page."""
    st.header("Module 2: Mini RAG System")

    module = ModuleData.get_module("module_2")
    if module:
        st.markdown(f"**{module['description']}**")

    tabs = st.tabs(["📋 Tasks", "🎯 Demo", "📄 Details"])

    with tabs[0]:
        st.markdown("### Tasks Overview")
        for task in module.get("tasks", []):
            with st.expander(f"📝 {task['title']}"):
                st.markdown(task["description"])

    with tabs[1]:
        render_rag_demo()

    with tabs[2]:
        task_id = st.selectbox(
            "Select task:",
            ["task_2_1", "task_2_2"],
            format_func=lambda x: f"Task {x.split('_')[1]}.{x.split('_')[2]}",
        )
        render_task_detail("module_2", task_id)


def render_module_review() -> None:
    """Render Module 3 page."""
    st.header("Module 3: Technical Design Review")

    module = ModuleData.get_module("module_3")
    if module:
        st.markdown(f"**{module['description']}**")

    tabs = st.tabs(["📋 Tasks", "🎯 Demo", "📄 Details"])

    with tabs[0]:
        st.markdown("### Tasks Overview")
        for task in module.get("tasks", []):
            with st.expander(f"📝 {task['title']}"):
                st.markdown(task["description"])

    with tabs[1]:
        render_review_demo()

    with tabs[2]:
        task_id = st.selectbox(
            "Select task:",
            ["task_3_1", "task_3_2", "task_3_3", "task_3_4"],
            format_func=lambda x: f"Task {x.split('_')[1]}.{x.split('_')[2]}",
        )
        render_task_detail("module_3", task_id)


def main():
    """Main entry point for the Streamlit application."""

    st.set_page_config(
        page_title="AI Systems Assessment", page_icon="🤖", layout="wide"
    )

    api_configured = is_api_configured()

    if api_configured:
        st.success("✅ API Key configured - Full functionality enabled")
    else:
        st.warning(
            "⚠️ API Key not configured - Running in demo mode. Set OPENAI_API_KEY in .env for full functionality."
        )

    st.title("🤖 AI Systems Assessment Platform")
    st.markdown("### Multi-Agent System for Technical Assessment")

    st.markdown("""
    This platform demonstrates a multi-agent architecture for:
    - **Message Classification** using LLM
    - **RAG System** for internal Q&A  
    - **Technical Design Review** for production systems
    """)

    st.divider()

    st.sidebar.title("🧭 Navigation")

    options = [
        "Home",
        "Modules Overview",
        "Module 1: Classification",
        "Module 2: RAG System",
        "Module 3: Design Review",
    ]

    selection = st.sidebar.radio("Go to:", options)

    st.sidebar.title("ℹ️ About")
    api_status = "✅ Configured" if api_configured else "⚠️ Demo Mode"
    st.sidebar.info(f"""
**AI Systems Assessment**

Multi-agent platform demonstrating:
- LangChain agent orchestration
- Structured output handling
- RAG with source citation
- Technical design review

**API Status:** {api_status}
""")

    page_functions = {
        "Home": render_home,
        "Modules Overview": render_modules_overview,
        "Module 1: Classification": render_module_classification,
        "Module 2: RAG System": render_module_rag,
        "Module 3: Design Review": render_module_review,
    }

    if selection in page_functions:
        page_functions[selection]()


if __name__ == "__main__":
    main()
