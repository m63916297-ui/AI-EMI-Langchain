import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

try:
    import streamlit as st
    from streamlit.runtime.scriptrunner import RerunException, RerunData
except ImportError:
    import streamlit as st

from typing import Dict, Any, List, Optional


from app.data.modules import ModuleData
from app.agents.tools import (
    simulate_classification,
    answer_with_rag,
    review_system_design,
    list_modules,
    get_module_info,
    get_task_detail,
)
from app.config import is_api_configured


class TemplateRenderer:
    """Handles rendering of different view templates."""

    @staticmethod
    def render_module_card(module: Dict[str, Any]) -> None:
        """Render a module as an expandable card."""
        with st.expander(f"📚 {module['title']}", expanded=False):
            st.markdown(f"**Description:** {module['description']}")
            st.markdown(f"**Tasks:** {module['task_count']}")

            st.markdown("### Tasks:")
            for task in module.get("tasks", []):
                st.markdown(f"- **{task['title']}**")

    @staticmethod
    def render_task_detail(module_id: str, task_id: str) -> None:
        """Render detailed view of a specific task."""
        try:
            result = get_task_detail(module_id, task_id)
            if "error" in result:
                st.error(result["error"])
                return

            task = result["task"]

            st.subheader(task["title"])
            st.markdown(f"**{result['module_title']}**")
            st.markdown("---")

            st.markdown("### Description")
            st.markdown(task["description"])

            if task.get("content"):
                st.markdown("### Content")
                st.info(task["content"])

            if task.get("code"):
                st.markdown("### Code")
                st.code(task["code"], language="python")

        except Exception as e:
            st.error(f"Error loading task: {str(e)}")

    @staticmethod
    def render_classification_demo() -> None:
        """Render message classification demonstration."""
        st.markdown("### Message Classification Demo")

        col1, col2 = st.columns(2)
        with col1:
            message = st.text_area(
                "Message to classify:",
                height=100,
                placeholder="Enter a message to classify...",
            )
        with col2:
            channel = st.selectbox("Channel:", ["email", "whatsapp", "web_form"])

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
                                "Confidence",
                                f"{result.get('confidence', 0) * 100:.0f}%",
                            )
                        with col3:
                            needs_review = result.get("needs_human_review", False)
                            st.metric(
                                "Human Review",
                                "Required" if needs_review else "Not Required",
                            )

                        st.markdown(f"**Reasoning:** {result.get('reasoning', 'N/A')}")

                        if result.get("alternative_category"):
                            st.markdown(
                                f"**Alternative:** {result['alternative_category']}"
                            )
                    except Exception as e:
                        st.error(f"Error: {str(e)}")
            else:
                st.warning("Please enter a message to classify.")

    @staticmethod
    def render_rag_demo() -> None:
        """Render RAG system demonstration."""
        st.markdown("### RAG System Demo")

        question = st.text_input(
            "Ask a question:", placeholder="e.g., When is support available?"
        )

        example_questions = [
            "When is support available?",
            "How long does it take to get a quote?",
            "Can I sign a contract without approval?",
        ]

        st.markdown("**Try these questions:**")
        cols = st.columns(3)
        for i, eq in enumerate(example_questions):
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

    @staticmethod
    def render_review_demo() -> None:
        """Render system design review demonstration."""
        st.markdown("### Technical Design Review Demo")

        system_desc = st.text_area(
            "System description to review:",
            height=150,
            value="The anomaly detection system uses machine learning models to monitor operational data in real time. It learns normal behavior patterns and automatically detects anomalies with high accuracy and minimal false positives.",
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

                    st.markdown("#### Concerns")
                    for concern in result.get("concerns", []):
                        st.markdown(f"- ⚠️ {concern}")

                    st.markdown("#### Recommendations")
                    for rec in result.get("recommendations", []):
                        st.markdown(f"✅ {rec}")

                    st.markdown(
                        f"**Overall Assessment:** {result.get('overall_assessment', 'N/A')}"
                    )
                except Exception as e:
                    st.error(f"Error: {str(e)}")


class UIManager:
    """Manages Streamlit UI layout and interactions."""

    def __init__(self):
        self.renderer = TemplateRenderer()
        try:
            self.modules = list_modules.invoke({})
        except Exception:
            self.modules = {"modules": [], "total_modules": 0, "total_tasks": 0}

    def render_header(self) -> None:
        """Render application header."""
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

    def render_navigation(self) -> str:
        """Render navigation sidebar and return selected option."""
        st.sidebar.title("Navigation")

        options = [
            "Home",
            "Modules Overview",
            "Module 1: Classification",
            "Module 2: RAG System",
            "Module 3: Design Review",
        ]

        selection = st.sidebar.radio("Go to:", options)

        st.sidebar.title("About")
        api_status = "✅ Configured" if is_api_configured() else "⚠️ Demo Mode"
        st.sidebar.info(f"""
**AI Systems Assessment**

A multi-agent platform demonstrating:
- LangChain agent orchestration
- Structured output handling
- RAG with source citation
- Technical design review

**API Status:** {api_status}
""")

        return selection

    def render_home(self) -> None:
        """Render home page."""
        st.header("Welcome to AI Systems Assessment")

        st.markdown("### Available Modules")

        modules_data = self.modules
        if "modules" in modules_data:
            for module in modules_data["modules"]:
                self.renderer.render_module_card(module)

        st.markdown("### Quick Actions")

        col1, col2, col3 = st.columns(3)

        with col1:
            st.markdown("#### 📧 Message Classification")
            if st.button("Try Classification Demo", key="home_classify"):
                st.session_state["page"] = "Module 1: Classification"
                st.rerun()

        with col2:
            st.markdown("#### 📚 RAG Q&A")
            if st.button("Try RAG Demo", key="home_rag"):
                st.session_state["page"] = "Module 2: RAG System"
                st.rerun()

        with col3:
            st.markdown("#### 🔍 Design Review")
            if st.button("Try Review Demo", key="home_review"):
                st.session_state["page"] = "Module 3: Design Review"
                st.rerun()

    def render_modules_overview(self) -> None:
        """Render modules overview page."""
        st.header("Modules Overview")

        modules_data = self.modules

        if "total_modules" in modules_data:
            col1, col2, col3 = st.columns(3)
            col1.metric("Total Modules", modules_data["total_modules"])
            col2.metric("Total Tasks", modules_data["total_tasks"])
            col3.metric("Status", "Active")

        st.markdown("---")

        for module in modules_data.get("modules", []):
            self.renderer.render_module_card(module)
            st.markdown("---")

    def render_module_classification(self) -> None:
        """Render Module 1 page."""
        st.header("Module 1: Message Classification")

        try:
            module_info = get_module_info("module_1")
        except Exception as e:
            st.error(f"Error loading module: {str(e)}")
            return

        if "module" in module_info:
            st.markdown(f"**{module_info['module']['description']}**")

        tabs = st.tabs(["Tasks", "Demo", "Details"])

        with tabs[0]:
            st.markdown("### Tasks")
            for task in module_info.get("tasks", []):
                with st.expander(f"📝 {task['title']}"):
                    st.markdown(task["description"])

        with tabs[1]:
            self.renderer.render_classification_demo()

        with tabs[2]:
            task_id = st.selectbox(
                "Select task:",
                ["task_1_1", "task_1_2", "task_1_3"],
                format_func=lambda x: f"Task {x.split('_')[1]}.{x.split('_')[2]}",
            )
            self.renderer.render_task_detail("module_1", task_id)

    def render_module_rag(self) -> None:
        """Render Module 2 page."""
        st.header("Module 2: Mini RAG System")

        try:
            module_info = get_module_info("module_2")
        except Exception as e:
            st.error(f"Error loading module: {str(e)}")
            return

        if "module" in module_info:
            st.markdown(f"**{module_info['module']['description']}**")

        tabs = st.tabs(["Tasks", "Demo", "Details"])

        with tabs[0]:
            st.markdown("### Tasks")
            for task in module_info.get("tasks", []):
                with st.expander(f"📝 {task['title']}"):
                    st.markdown(task["description"])

        with tabs[1]:
            self.renderer.render_rag_demo()

        with tabs[2]:
            task_id = st.selectbox(
                "Select task:",
                ["task_2_1", "task_2_2"],
                format_func=lambda x: f"Task {x.split('_')[1]}.{x.split('_')[2]}",
            )
            self.renderer.render_task_detail("module_2", task_id)

    def render_module_review(self) -> None:
        """Render Module 3 page."""
        st.header("Module 3: Technical Design Review")

        try:
            module_info = get_module_info("module_3")
        except Exception as e:
            st.error(f"Error loading module: {str(e)}")
            return

        if "module" in module_info:
            st.markdown(f"**{module_info['module']['description']}**")

        tabs = st.tabs(["Tasks", "Demo", "Details"])

        with tabs[0]:
            st.markdown("### Tasks")
            for task in module_info.get("tasks", []):
                with st.expander(f"📝 {task['title']}"):
                    st.markdown(task["description"])

        with tabs[1]:
            self.renderer.render_review_demo()

        with tabs[2]:
            task_id = st.selectbox(
                "Select task:",
                ["task_3_1", "task_3_2", "task_3_3", "task_3_4"],
                format_func=lambda x: f"Task {x.split('_')[1]}.{x.split('_')[2]}",
            )
            self.renderer.render_task_detail("module_3", task_id)


def render_page(selection: str) -> None:
    """Render the appropriate page based on selection."""
    ui = UIManager()

    page_functions = {
        "Home": ui.render_home,
        "Modules Overview": ui.render_modules_overview,
        "Module 1: Classification": ui.render_module_classification,
        "Module 2: RAG System": ui.render_module_rag,
        "Module 3: Design Review": ui.render_module_review,
    }

    if selection in page_functions:
        page_functions[selection]()


def main():
    """Main entry point for the Streamlit application."""

    if "page" not in st.session_state:
        st.session_state["page"] = "Home"

    ui = UIManager()
    ui.render_header()

    selection = ui.render_navigation()

    if "page" in st.session_state and st.session_state["page"]:
        selection = st.session_state["page"]

    render_page(selection)


if __name__ == "__main__":
    main()
