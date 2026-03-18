"""
AI Systems Assessment Platform - Streamlit UI
Simplified version without LangChain dependencies
"""

import os
import sys

dir_path = os.path.dirname(os.path.dirname(os.path.realpath(__file__)))
sys.path.insert(0, dir_path)

import streamlit as st


def load_data():
    """Load module data."""
    from app.data.modules import (
        ModuleData,
        simulate_classification,
        answer_with_rag,
        review_system_design,
    )

    return ModuleData, simulate_classification, answer_with_rag, review_system_design


def render_module_card(module):
    with st.expander(f"📚 {module['title']}", expanded=False):
        st.markdown(f"**Description:** {module['description']}")
        st.markdown(f"**Tasks:** {module['task_count']}")
        for task in module.get("tasks", []):
            st.markdown(f"- **{task['title']}**")


def render_task_detail(module_id, task_id):
    ModuleData = load_data()[0]
    result = ModuleData.get_task(module_id, task_id)

    if result is None:
        st.error(f"Task {task_id} not found")
        return

    st.subheader(result.get("title", ""))
    st.markdown(f"**{result.get('module_title', '')}**")
    st.markdown("---")

    st.markdown("### Description")
    st.markdown(result.get("description", ""))

    if result.get("content"):
        st.markdown("### Content")
        st.info(result["content"])

    if result.get("code"):
        st.markdown("### Code")
        st.code(result["code"], language="python")

    if result.get("examples"):
        st.markdown("### Examples")
        for i, ex in enumerate(result["examples"]):
            with st.expander(f"Example {i + 1}: {ex.get('channel')}"):
                st.markdown(f"**Channel:** {ex.get('channel')}")
                st.markdown(f"**Message:** {ex.get('message')}")
                st.markdown("**Output:**")
                st.json(ex.get("output", {}))
                st.markdown(f"**Rationale:** {ex.get('rationale')}")


def render_classification_demo():
    ModuleData, sim_class, _, _ = load_data()
    st.markdown("### Message Classification Demo")

    col1, col2 = st.columns([2, 1])
    msg = col1.text_area("Message:", height=70, placeholder="Enter message...")
    ch = col2.selectbox("Channel:", ["email", "whatsapp", "web_form"])

    if st.button("Classify"):
        if msg:
            result = sim_class(msg, ch)
            r, c1, c2 = st.columns([2, 1, 1])
            c1.metric("Category", result["category"])
            c2.metric("Confidence", f"{result['confidence'] * 100:.0f}%")
            st.markdown(f"**Reasoning:** {result['reasoning']}")
            if result.get("alternative_category"):
                st.markdown(f"**Alternative:** {result['alternative_category']}")
        else:
            st.warning("Enter a message")


def render_rag_demo():
    _, _, ans_rag, _ = load_data()
    st.markdown("### RAG System Demo")

    q = st.text_input("Question:", placeholder="When is support available?")

    if st.button("Ask") and q:
        result = ans_rag(q)
        st.success(result["answer"])
        if result.get("sources"):
            st.markdown("**Sources:**")
            for s in result["sources"]:
                st.code(s)


def render_review_demo():
    _, _, _, rev_design = load_data()
    st.markdown("### Technical Design Review Demo")

    desc = st.text_area(
        "System description:",
        value="The anomaly detection system uses machine learning models to monitor operational data in real time. It learns normal behavior patterns and automatically detects anomalies with high accuracy.",
        height=80,
    )

    if st.button("Review"):
        result = rev_design(desc)
        st.markdown("**Concerns:**")
        for c in result["concerns"]:
            st.markdown(f"- {c}")
        st.markdown("**Recommendations:**")
        for r in result["recommendations"]:
            st.markdown(f"- {r}")
        st.error(result["overall_assessment"])


def render_home():
    ModuleData, _, _, _ = load_data()
    st.header("Welcome to AI Systems Assessment")
    st.markdown("### Available Modules")

    for m in ModuleData.get_all_modules():
        render_module_card(m)


def render_modules_overview():
    ModuleData, _, _, _ = load_data()
    st.header("Modules Overview")
    mods = ModuleData.get_all_modules()
    c1, c2 = st.columns(2)
    c1.metric("Modules", len(mods))
    c2.metric("Tasks", sum(m["task_count"] for m in mods))
    for m in mods:
        render_module_card(m)


def render_module_classification():
    ModuleData, _, _, _ = load_data()
    st.header("Module 1: Message Classification")
    m = ModuleData.get_module("module_1")
    if m:
        st.markdown(f"**{m['description']}**")

    t = st.tabs(["Tasks", "Demo", "Details"])
    with t[0]:
        if m:
            for task in m["tasks"]:
                st.markdown(f"**{task['title']}** - {task['description']}")
    with t[1]:
        render_classification_demo()
    with t[2]:
        tid = st.selectbox("Task:", ["task_1_1", "task_1_2", "task_1_3"])
        render_task_detail("module_1", tid)


def render_module_rag():
    ModuleData, _, _, _ = load_data()
    st.header("Module 2: Mini RAG System")
    m = ModuleData.get_module("module_2")
    if m:
        st.markdown(f"**{m['description']}**")

    t = st.tabs(["Tasks", "Demo", "Details"])
    with t[0]:
        if m:
            for task in m["tasks"]:
                st.markdown(f"**{task['title']}** - {task['description']}")
    with t[1]:
        render_rag_demo()
    with t[2]:
        tid = st.selectbox("Task:", ["task_2_1", "task_2_2"])
        render_task_detail("module_2", tid)


def render_module_review():
    ModuleData, _, _, _ = load_data()
    st.header("Module 3: Technical Design Review")
    m = ModuleData.get_module("module_3")
    if m:
        st.markdown(f"**{m['description']}**")

    t = st.tabs(["Tasks", "Demo", "Details"])
    with t[0]:
        if m:
            for task in m["tasks"]:
                st.markdown(f"**{task['title']}** - {task['description']}")
    with t[1]:
        render_review_demo()
    with t[2]:
        tid = st.selectbox("Task:", ["task_3_1", "task_3_2", "task_3_3", "task_3_4"])
        render_task_detail("module_3", tid)


def main():
    st.set_page_config(
        page_title="AI Systems Assessment", page_icon="🤖", layout="wide"
    )

    st.warning("Demo Mode - Works without API key")
    st.title("AI Systems Assessment Platform")
    st.markdown("**Message Classification | RAG System | Technical Design Review**")
    st.divider()

    st.sidebar.title("Navigation")
    sel = st.sidebar.radio(
        "Go to:",
        [
            "Home",
            "Modules Overview",
            "Module 1: Classification",
            "Module 2: RAG System",
            "Module 3: Design Review",
        ],
    )

    pages = {
        "Home": render_home,
        "Modules Overview": render_modules_overview,
        "Module 1: Classification": render_module_classification,
        "Module 2: RAG System": render_module_rag,
        "Module 3: Design Review": render_module_review,
    }

    if sel in pages:
        pages[sel]()


if __name__ == "__main__":
    main()
