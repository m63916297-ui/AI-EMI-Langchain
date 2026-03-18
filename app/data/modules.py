"""
Module and Task Data
"""

from dataclasses import dataclass
from typing import List, Optional, Dict


@dataclass
class Task:
    task_id: str
    title: str
    description: str
    content: Optional[str] = None
    code: Optional[str] = None
    examples: Optional[List[Dict]] = None


@dataclass
class Module:
    module_id: str
    title: str
    description: str
    tasks: List[Task]


class ModuleData:
    MODULES = [
        Module(
            module_id="module_1",
            title="Module 1 - Message Classification Using an LLM",
            description="Designing a robust classification system for multi-channel business communications using LLM with structured outputs.",
            tasks=[
                Task(
                    task_id="task_1_1",
                    title="Task 1 - Prompt Design",
                    description="Design a prompt to maximize classification accuracy.",
                    content="""CATEGORY DEFINITIONS:
1. SUPPORT - Technical issues, bugs, product malfunctions
2. SALES - Inquiries about products, pricing
3. QUOTATION - Requests for price quotes
4. COMPLAINT_ESCALATION - Dissatisfaction, threats to escalate
5. SUPPLIER - Vendor communications
6. SPAM_IRRELEVANT - Promotional, irrelevant content

OUTPUT FORMAT:
{"category": "CATEGORY_NAME", "confidence": 0.95, "reasoning": "..."}""",
                ),
                Task(
                    task_id="task_1_2",
                    title="Task 2 - Classification Function",
                    description="Implement classification function with error handling.",
                    code="""class MessageCategory(Enum):
    SUPPORT = "SUPPORT"
    SALES = "SALES"
    QUOTATION = "QUOTATION"
    COMPLAINT_ESCALATION = "COMPLAINT_ESCALATION"
    SUPPLIER = "SUPPLIER"
    SPAM_IRRELEVANT = "SPAM_IRRELEVANT"

def classify_message(message, channel="unknown"):
    pass""",
                ),
                Task(
                    task_id="task_1_3",
                    title="Task 3 - Examples",
                    description="Example messages with expected outputs.",
                    examples=[
                        {
                            "channel": "Email",
                            "message": "Can't login for 3 days... unacceptable!",
                            "output": {
                                "category": "COMPLAINT_ESCALATION",
                                "confidence": 0.87,
                            },
                            "rationale": "Frustration with urgency",
                        },
                        {
                            "channel": "WhatsApp",
                            "message": "Pricing for enterprise plan? 50 users",
                            "output": {"category": "QUOTATION", "confidence": 0.94},
                            "rationale": "Explicit pricing request",
                        },
                        {
                            "channel": "Web Form",
                            "message": "WIN FREE IPHONE! Click here NOW!!!",
                            "output": {
                                "category": "SPAM_IRRELEVANT",
                                "confidence": 0.99,
                            },
                            "rationale": "Spam patterns",
                        },
                    ],
                ),
            ],
        ),
        Module(
            module_id="module_2",
            title="Module 2 - Mini RAG System",
            description="RAG system for internal Q&A with source citation.",
            tasks=[
                Task(
                    task_id="task_2_1",
                    title="Task 1 - Implementation",
                    description="Implement RAG with keyword matching.",
                    code="""class MiniRAGSystem:
    def __init__(self):
        self.documents = {
            "DOC_1": ("Support hours Mon-Fri 8am-6pm", ["support", "hours"]),
            "DOC_2": ("Quotations within 24 hours", ["quotation", "24"]),
            "DOC_3": ("Contracts need legal approval", ["contract", "legal"])
        }""",
                ),
                Task(
                    task_id="task_2_2",
                    title="Task 2 - Explanation",
                    description="Relevance scoring and hallucination prevention.",
                    content="""Relevance Scoring:
- Keyword overlap (30%): Direct word matching
- Semantic expansion (20%): Synonyms
- Question-type detection (40%): When, how

Hallucination Prevention:
- Only use retrieved content
- Fallback when no match
- Source attribution required""",
                ),
            ],
        ),
        Module(
            module_id="module_3",
            title="Module 3 - Technical Design Review",
            description="Critical evaluation of anomaly detection system design.",
            tasks=[
                Task(
                    task_id="task_3_1",
                    title="Task 1 - Structured Review",
                    description="Identify concerns in initial design.",
                    content="""Concerns:
1. Data quality undefined
2. Algorithm unspecified
3. "High accuracy" meaningless
4. No latency specs
5. No drift detection
6. No human oversight""",
                ),
                Task(
                    task_id="task_3_2",
                    title="Task 2 - Improved Design",
                    description="Hybrid approach with statistical methods.",
                    content="""Recommended Approach:
1. Statistical baseline (CUSUM, EWMA)
2. Unsupervised ML (isolation forest)
3. Domain-specific rules

Human Review Required:
- Novel patterns
- High-impact alerts""",
                ),
                Task(
                    task_id="task_3_3",
                    title="Task 3 - Evaluation Strategy",
                    description="Metrics and validation approach.",
                    content="""Metrics to Use:
- Precision@k: >80%
- Recall: >95%
- False Positive Rate: <5/day

Avoid: Overall accuracy, F1 without context""",
                ),
                Task(
                    task_id="task_3_4",
                    title="Task 4 - Corrected Summary",
                    description="Engineering-ready description.",
                    content="""Revised: "The anomaly detection system combines SPC with ML, targeting <5 false positives/day and >95% recall. Uses 5-minute windows. Human review mandatory for novel patterns.""",
                ),
            ],
        ),
    ]

    @staticmethod
    def get_all_modules():
        return [
            {
                "module_id": m.module_id,
                "title": m.title,
                "description": m.description,
                "task_count": len(m.tasks),
                "tasks": [
                    {
                        "task_id": t.task_id,
                        "title": t.title,
                        "description": t.description,
                    }
                    for t in m.tasks
                ],
            }
            for m in ModuleData.MODULES
        ]

    @staticmethod
    def get_module(module_id: str):
        for m in ModuleData.MODULES:
            if m.module_id == module_id:
                return {
                    "module_id": m.module_id,
                    "title": m.title,
                    "description": m.description,
                    "tasks": [
                        {
                            "task_id": t.task_id,
                            "title": t.title,
                            "description": t.description,
                        }
                        for t in m.tasks
                    ],
                }
        return None

    @staticmethod
    def get_task(module_id: str, task_id: str):
        for m in ModuleData.MODULES:
            if m.module_id == module_id:
                for t in m.tasks:
                    if t.task_id == task_id:
                        return {
                            "module_title": m.title,
                            "title": t.title,
                            "description": t.description,
                            "content": t.content,
                            "code": t.code,
                            "examples": t.examples,
                        }
        return None


def simulate_classification(message: str, channel: str = "email") -> dict:
    msg = message.lower()
    if any(w in msg for w in ["quote", "price", "cost"]):
        return {
            "category": "QUOTATION",
            "confidence": 0.92,
            "reasoning": "Requests pricing",
            "alternative_category": "SALES",
            "needs_human_review": False,
        }
    if any(w in msg for w in ["problem", "issue", "error", "can't", "login"]):
        return {
            "category": "SUPPORT",
            "confidence": 0.88,
            "reasoning": "Technical issue",
            "alternative_category": "COMPLAINT_ESCALATION",
            "needs_human_review": False,
        }
    if any(w in msg for w in ["unacceptable", "frustrat", "escalat", "complaint"]):
        return {
            "category": "COMPLAINT_ESCALATION",
            "confidence": 0.87,
            "reasoning": "Dissatisfaction",
            "alternative_category": "SUPPORT",
            "needs_human_review": False,
        }
    if any(w in msg for w in ["vendor", "supplier", "invoice"]):
        return {
            "category": "SUPPLIER",
            "confidence": 0.85,
            "reasoning": "Vendor",
            "alternative_category": None,
            "needs_human_review": False,
        }
    if any(w in msg for w in ["free", "winner", "click", "!!!"]):
        return {
            "category": "SPAM_IRRELEVANT",
            "confidence": 0.95,
            "reasoning": "Spam",
            "alternative_category": None,
            "needs_human_review": False,
        }
    return {
        "category": "SALES",
        "confidence": 0.75,
        "reasoning": "General",
        "alternative_category": "QUOTATION",
        "needs_human_review": False,
    }


def answer_with_rag(question: str) -> dict:
    q = question.lower()
    if "support" in q or "hours" in q:
        return {"answer": "Support hours: Mon-Fri 8am-6pm", "sources": ["DOC_1"]}
    if "quote" in q or "price" in q:
        return {"answer": "Quotations within 24 hours", "sources": ["DOC_2"]}
    if "contract" in q or "sign" in q or "legal" in q:
        return {"answer": "Contracts require legal approval", "sources": ["DOC_3"]}
    return {"answer": "No information available", "sources": []}


def review_system_design(system_description: str = "", focus_area: str = None) -> dict:
    return {
        "concerns": [
            "Algorithm unspecified",
            "Data quality undefined",
            "No drift detection",
            "No latency specs",
            "No human oversight",
        ],
        "recommendations": [
            "Use SPC methods",
            "Define SLAs",
            "Implement drift detection",
            "Set latency",
            "Define review points",
        ],
        "overall_assessment": "Requires improvement for production",
    }
