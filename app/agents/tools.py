"""
Agent Tools for AI Systems Assessment
"""

from typing import Dict, Any, List, Optional
from langchain_core.tools import tool


@tool
def route_query(query: str) -> Dict[str, Any]:
    """
    Route user query to the appropriate specialized agent.

    Args:
        query: The user's input query

    Returns:
        Dictionary with target_agent, reason, and confidence
    """
    query_lower = query.lower()

    if any(
        word in query_lower
        for word in [
            "classify",
            "message",
            "category",
            "support",
            "sales",
            "quotation",
            "spam",
            "complaint",
        ]
    ):
        return {
            "target_agent": "classifier",
            "reason": "Query relates to message classification",
            "confidence": 0.95,
        }
    elif any(
        word in query_lower
        for word in [
            "rag",
            "retrieve",
            "document",
            "knowledge",
            "answer",
            "question",
            "source",
        ]
    ):
        return {
            "target_agent": "rag",
            "reason": "Query relates to RAG or document retrieval",
            "confidence": 0.90,
        }
    elif any(
        word in query_lower
        for word in [
            "review",
            "anomaly",
            "detection",
            "design",
            "metric",
            "evaluation",
            "validate",
        ]
    ):
        return {
            "target_agent": "reviewer",
            "reason": "Query relates to technical design review",
            "confidence": 0.88,
        }
    else:
        return {
            "target_agent": "orchestrator",
            "reason": "General query or requires multiple agents",
            "confidence": 0.75,
        }


@tool
def get_module_info(module_id: Optional[str] = None) -> Dict[str, Any]:
    """
    Get information about modules and tasks.

    Args:
        module_id: Specific module ID (module_1, module_2, module_3) or None for all

    Returns:
        Module data with tasks
    """
    from app.data.modules import ModuleData

    if module_id:
        result = ModuleData.get_module(module_id)
        if result:
            return {"module": result, "task_count": len(result.get("tasks", []))}
        return {"error": f"Module {module_id} not found"}

    return {
        "modules": ModuleData.get_all_modules(),
        "total_modules": len(ModuleData.MODULES),
        "total_tasks": sum(len(m.tasks) for m in ModuleData.MODULES),
    }


@tool
def get_task_detail(module_id: str, task_id: str) -> Dict[str, Any]:
    """
    Get detailed information about a specific task.

    Args:
        module_id: The module ID (module_1, module_2, module_3)
        task_id: The task ID (task_1_1, task_1_2, etc.)

    Returns:
        Detailed task information including code and content
    """
    from app.data.modules import ModuleData

    result = ModuleData.get_task(module_id, task_id)
    if result:
        return result
    return {"error": f"Task {task_id} not found in module {module_id}"}


@tool
def list_modules() -> List[Dict[str, Any]]:
    """
    List all available modules with their basic information.

    Returns:
        List of modules with ID, title, description, and task count
    """
    from app.data.modules import ModuleData

    return ModuleData.get_all_modules()


@tool
def simulate_classification(message: str, channel: str = "email") -> Dict[str, Any]:
    """
    Simulate message classification (for demonstration).

    Args:
        message: The message to classify
        channel: Source channel

    Returns:
        Simulated classification result
    """
    message_lower = message.lower()

    if any(
        word in message_lower
        for word in ["quote", "price", "cost", "estimate", "pricing"]
    ):
        return {
            "category": "QUOTATION",
            "confidence": 0.92,
            "reasoning": "Message explicitly requests pricing information.",
            "alternative_category": "SALES",
            "needs_human_review": False,
        }
    elif any(
        word in message_lower
        for word in [
            "problem",
            "issue",
            "bug",
            "error",
            "can't",
            "cannot",
            "login",
            "help",
        ]
    ):
        return {
            "category": "SUPPORT",
            "confidence": 0.88,
            "reasoning": "Reports a technical issue requiring assistance.",
            "alternative_category": "COMPLAINT_ESCALATION",
            "needs_human_review": False,
        }
    elif any(
        word in message_lower
        for word in [
            "unacceptable",
            "frustrat",
            "escalat",
            "manager",
            "complaint",
            "terrible",
            "worst",
        ]
    ):
        return {
            "category": "COMPLAINT_ESCALATION",
            "confidence": 0.87,
            "reasoning": "Expression of dissatisfaction with escalation indicators.",
            "alternative_category": "SUPPORT",
            "needs_human_review": False,
        }
    elif any(
        word in message_lower
        for word in ["vendor", "supplier", "invoice", "procurement", "partner"]
    ):
        return {
            "category": "SUPPLIER",
            "confidence": 0.85,
            "reasoning": "Communication from vendor or business partner.",
            "alternative_category": None,
            "needs_human_review": False,
        }
    elif any(
        word in message_lower
        for word in [
            "free",
            "winner",
            "click",
            "limited",
            "!!!",
            "congratulations",
            "promo",
        ]
    ):
        return {
            "category": "SPAM_IRRELEVANT",
            "confidence": 0.95,
            "reasoning": "Classic spam pattern detected.",
            "alternative_category": None,
            "needs_human_review": False,
        }
    else:
        return {
            "category": "SALES",
            "confidence": 0.75,
            "reasoning": "General product or service inquiry.",
            "alternative_category": "QUOTATION",
            "needs_human_review": False,
        }


@tool
def answer_with_rag(question: str) -> Dict[str, Any]:
    """
    Answer a question using the RAG system.

    Args:
        question: The question to answer

    Returns:
        Answer with source citations
    """
    import re

    knowledge_base = {
        "DOC_1": "Support hours are Monday to Friday from 8am to 6pm.",
        "DOC_2": "Quotations are answered within a maximum of 24 business hours.",
        "DOC_3": "Contracts require legal approval before being signed.",
    }

    keywords_map = {
        "DOC_1": [
            "support",
            "hours",
            "monday",
            "friday",
            "time",
            "available",
            "open",
            "schedule",
        ],
        "DOC_2": [
            "quotation",
            "quote",
            "price",
            "cost",
            "estimate",
            "respond",
            "answer",
            "24",
            "business",
            "how long",
        ],
        "DOC_3": [
            "contract",
            "legal",
            "approval",
            "sign",
            "agreement",
            "can i",
            "need to",
        ],
    }

    question_lower = question.lower()
    question_words = set(re.findall(r"\w+", question_lower))

    scores = {}
    for doc_id, keywords in keywords_map.items():
        score = 0
        keyword_matches = len(set(keywords) & question_words)
        score += keyword_matches * 0.3

        if "when" in question_words and doc_id == "DOC_1":
            score += 0.4
        if "how long" in question_lower or "time" in question_words:
            if doc_id in ["DOC_1", "DOC_2"]:
                score += 0.3
        if "contract" in question_words or "sign" in question_words:
            if doc_id == "DOC_3":
                score += 0.5

        scores[doc_id] = score

    relevant_docs = sorted(scores.items(), key=lambda x: x[1], reverse=True)
    relevant_docs = [(doc_id, score) for doc_id, score in relevant_docs if score > 0]

    if not relevant_docs:
        return {
            "answer": "I don't have information available to answer this question.",
            "sources": [],
        }

    if relevant_docs[0][1] > 0:
        doc_id = relevant_docs[0][0]
        answer = f"Based on our records: {knowledge_base[doc_id]}"
        return {"answer": answer, "sources": [doc_id]}

    return {
        "answer": "I don't have information available to answer this question.",
        "sources": [],
    }


@tool
def review_system_design(
    system_description: str, focus_area: Optional[str] = None
) -> Dict[str, Any]:
    """
    Perform a technical review of a system design.

    Args:
        system_description: Description of the system to review
        focus_area: Optional specific area to focus on

    Returns:
        Review results with concerns and recommendations
    """
    concerns = []
    recommendations = []

    if (
        "machine learning" in system_description.lower()
        and "anomaly" in system_description.lower()
    ):
        concerns.extend(
            [
                "Algorithm choice is unspecified - different anomaly types require different approaches",
                "Data quality requirements undefined",
                "No mention of concept drift or retraining strategy",
                "Missing latency specifications for 'real-time' requirement",
                "No human oversight or escalation paths defined",
            ]
        )

        recommendations.extend(
            [
                "Specify statistical baseline methods (CUSUM, EWMA)",
                "Define data quality SLAs (<1% missing values)",
                "Implement drift detection mechanisms",
                "Set concrete latency requirements (e.g., 5-minute windows)",
                "Define mandatory human review points for high-impact alerts",
            ]
        )

    if focus_area:
        if focus_area == "metrics":
            concerns.append("'High accuracy' is meaningless for anomaly detection")
            recommendations.append(
                "Use precision@k (>80%), recall (>95%), MTTD metrics"
            )
        elif focus_area == "deployment":
            concerns.append("No stress testing or shadow mode mentioned")
            recommendations.append(
                "Implement pre-production validation: backtesting, shadow mode, red team"
            )

    return {
        "concerns": concerns,
        "recommendations": recommendations,
        "overall_assessment": "Requires significant improvement for production deployment. Key issues: undefined metrics, no latency specs, no human oversight, no drift detection.",
    }


def create_agent_tools(agent_type: str):
    """
    Factory function to create tool sets for different agent types.

    Args:
        agent_type: Type of agent (orchestrator, classifier, rag, reviewer)

    Returns:
        List of tools for the agent
    """
    base_tools = [route_query, get_module_info, get_task_detail, list_modules]

    if agent_type == "classifier":
        return base_tools + [simulate_classification]
    elif agent_type == "rag":
        return base_tools + [answer_with_rag]
    elif agent_type == "reviewer":
        return base_tools + [review_system_design]
    else:
        return base_tools
