from pydantic import BaseModel, Field
from typing import List, Optional
from enum import Enum


class TaskStatus(str, Enum):
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"


class Task(BaseModel):
    task_id: str
    title: str
    description: str
    status: TaskStatus = TaskStatus.PENDING
    code: Optional[str] = None
    content: Optional[str] = None


class Module(BaseModel):
    module_id: str
    title: str
    description: str
    tasks: List[Task]


class ModuleData:
    MODULES = [
        Module(
            module_id="module_1",
            title="Module 1 — Message Classification Using an LLM",
            description="Designing a robust classification system for multi-channel business communications using Large Language Models with structured outputs and comprehensive error handling.",
            tasks=[
                Task(
                    task_id="task_1_1",
                    title="Task 1 — Prompt Design",
                    description="Design a prompt to maximize classification accuracy while enforcing structured outputs and minimizing ambiguity.",
                    content="""SYSTEM PROMPT FOR MESSAGE CLASSIFICATION

You are a message classification assistant for a business organization.
Your task is to classify incoming messages into exactly ONE category.

=== CATEGORY DEFINITIONS ===

1. SUPPORT - Technical issues, bugs, or product malfunctions
2. SALES - Inquiries about products, services, or pricing
3. QUOTATION - Explicit requests for price quotes or formal proposals
4. COMPLAINT_ESCALATION - Expressions of dissatisfaction or frustration
5. SUPPLIER - Communications from vendors or business partners
6. SPAM_IRRELEVANT - Unsolicited marketing or promotional content

=== OUTPUT FORMAT ===

You MUST respond with a valid JSON object in this exact format:
{
  "category": "CATEGORY_NAME",
  "confidence": 0.95,
  "reasoning": "Brief explanation of classification decision",
  "alternative_category": "SECOND_BEST_MATCH or null"
}""",
                ),
                Task(
                    task_id="task_1_2",
                    title="Task 2 — Classification Function (Simulated)",
                    description="Implement a classification function with robust error handling and structured output parsing.",
                    code="""import json
import re
from typing import Dict, Optional, Tuple
from dataclasses import dataclass
from enum import Enum

class MessageCategory(Enum):
    SUPPORT = "SUPPORT"
    SALES = "SALES"
    QUOTATION = "QUOTATION"
    COMPLAINT_ESCALATION = "COMPLAINT_ESCALATION"
    SUPPLIER = "SUPPLIER"
    SPAM_IRRELEVANT = "SPAM_IRRELEVANT"

@dataclass
class ClassificationResult:
    category: MessageCategory
    confidence: float
    reasoning: str
    alternative_category: Optional[MessageCategory]
    needs_human_review: bool

def classify_message(
    message: str,
    channel: str = "unknown",
    confidence_threshold: float = 0.70,
    require_human_review_below: float = 0.60
) -> ClassificationResult:
    # Step 1: Build the prompt
    prompt = build_classification_prompt(message, channel)
    
    # Step 2: Get LLM response (simulated)
    raw_output = simulate_llm_response(prompt)
    
    # Step 3: Parse the output
    parsed, error = parse_llm_output(raw_output)
    
    if error:
        return ClassificationResult(
            category=MessageCategory.SPAM_IRRELEVANT,
            confidence=0.0,
            reasoning=f"Classification error: {error}",
            alternative_category=None,
            needs_human_review=True
        )
    
    # Additional validation and return logic...
    return result""",
                ),
                Task(
                    task_id="task_1_3",
                    title="Task 3 — Examples",
                    description="Three example messages with their expected structured outputs demonstrating classification in action.",
                    content="""Example 1 - COMPLAINT_ESCALATION:
Message: "I've been trying to log into my account for three days and it keeps saying 'invalid credentials' even though I'm 100% sure my password is correct. This is unacceptable - I need to access my reports for a client meeting tomorrow!"
Output: { "category": "COMPLAINT_ESCALATION", "confidence": 0.87, "reasoning": "Reports login failure with explicit frustration and urgency indicators.", "alternative_category": "SUPPORT" }

Example 2 - QUOTATION:
Message: "Hi! Saw your product at the trade show. Can you send me pricing for the enterprise plan? We're a team of 50 looking to onboard next quarter."
Output: { "category": "QUOTATION", "confidence": 0.94, "reasoning": "Explicit request for pricing with specific team size and timeline.", "alternative_category": "SALES" }

Example 3 - SPAM_IRRELEVANT:
Message: "CONGRATULATIONS! You've been selected for a FREE iPhone 15! Click here to claim: bit.ly/free-iphone-2025 Limited time offer!!!"
Output: { "category": "SPAM_IRRELEVANT", "confidence": 0.99, "reasoning": "Classic spam pattern: urgency, free offer, suspicious link, excessive caps.", "alternative_category": null }""",
                ),
            ],
        ),
        Module(
            module_id="module_2",
            title="Module 2 — Mini RAG System (No External Files)",
            description="Building a Retrieval-Augmented Generation system for internal operational question answering with source citation and hallucination prevention.",
            tasks=[
                Task(
                    task_id="task_2_1",
                    title="Task 1 — Implementation",
                    description="Implement a lightweight RAG system using keyword matching and semantic similarity heuristics.",
                    code="""from typing import Dict, List, Tuple
import re
from dataclasses import dataclass

@dataclass
class Document:
    doc_id: str
    content: str
    keywords: List[str]

class MiniRAGSystem:
    def __init__(self):
        self.documents: Dict[str, Document] = {
            "DOC_1": Document(
                doc_id="DOC_1",
                content="Support hours are Monday to Friday from 8am to 6pm.",
                keywords=["support", "hours", "monday", "friday", "8am", "6pm"]
            ),
            "DOC_2": Document(
                doc_id="DOC_2",
                content="Quotations are answered within a maximum of 24 business hours.",
                keywords=["quotation", "quote", "price", "cost", "estimate"]
            ),
            "DOC_3": Document(
                doc_id="DOC_3",
                content="Contracts require legal approval before being signed.",
                keywords=["contract", "legal", "approval", "sign"]
            )
        }
    
    def calculate_relevance_score(self, question: str, doc: Document) -> float:
        # Multi-signal scoring approach
        pass
    
    def retrieve_documents(self, question: str, threshold: float = 0.1):
        # Retrieval and ranking logic
        pass
    
    def answer_question(self, question: str) -> Dict:
        relevant_docs = self.retrieve_documents(question)
        answer = self.generate_answer(question, relevant_docs)
        sources = [doc.doc_id for doc, _ in relevant_docs]
        return {"answer": answer, "sources": sources}""",
                ),
                Task(
                    task_id="task_2_2",
                    title="Task 2 — Explanation",
                    description="Document relevance determination and hallucination prevention strategy explanation.",
                    content="""Document Relevance Determination:
The system uses a multi-signal scoring approach:
- Keyword Overlap (30%): Direct word matching between question tokens and document keywords
- Semantic Expansion (20%): Recognizes synonyms and related terms
- Question-Type Detection (40%): Identifies question patterns and boosts relevant documents

Hallucination Prevention Strategy:
- Answer Generation Constraint: Only produces output derived from retrieved document content
- Explicit Fallback: Returns clear message when no documents meet threshold
- Source Attribution: Every answer includes source document IDs
- No Extrapolation: Does not synthesize new information beyond source documents""",
                ),
            ],
        ),
        Module(
            module_id="module_3",
            title="Module 3 — Technical Design Review: Anomaly Detection System",
            description="Critical evaluation and improvement of an LLM-generated system design for production deployment.",
            tasks=[
                Task(
                    task_id="task_3_1",
                    title="Task 1 — Structured Technical Review",
                    description="Identify critical concerns in the initial system design draft.",
                    content="""Key Concerns Identified:

1. Data Assumptions and Stability
   - Undefined data quality requirements
   - Missing values, sensor failures, format inconsistencies
   - Without data quality monitoring, model learns from corrupted data

2. Modeling Approach
   - Algorithm choice is unspecified
   - Point anomalies vs contextual vs collective anomalies require different approaches

3. Evaluation and Metrics
   - "High accuracy" is meaningless for anomaly detection
   - Real metrics: precision, recall, F1, business-specific costs

4. Production Deployment Realism
   - "Real-time" without latency specifications
   - Alert volume can overwhelm operations teams

5. Monitoring and Long-term Maintenance
   - No mention of concept drift or retraining
   - Model degradation over time not addressed

6. Human Oversight and Operational Risk
   - Absence of governance and escalation paths""",
                ),
                Task(
                    task_id="task_3_2",
                    title="Task 2 — Improved System Design",
                    description="Recommended hybrid approach combining statistical methods with machine learning.",
                    content="""Recommended Anomaly Detection Approach:

Hybrid approach combining:
1. Statistical baseline: SPC methods (CUSUM, EWMA) for mean shifts
2. Unsupervised ML: Isolation forest, one-class SVM for novel anomalies
3. Domain-specific rules: Hard-coded business rules for critical scenarios

Critical Data Characteristics:
- Temporal consistency: Accurate timestamps, timezone handling
- Sufficient historical baseline: 2-3 seasonal cycles
- Known change points: Document system changes
- Labeled incident history: Past anomalies for validation

Mandatory Human Review Points:
- Novel anomaly patterns
- High-impact alerts
- Model confidence below threshold
- Alerts coinciding with known events
- Pattern changes in monitored data""",
                ),
                Task(
                    task_id="task_3_3",
                    title="Task 3 — Evaluation & Validation Strategy",
                    description="Metrics to use and pre-production validation strategy.",
                    content="""Metrics to Use:
- Precision@k: >80% for top 10 daily alerts
- Recall on known incidents: >95% for critical incidents
- MTTD (Mean Time to Detection): Domain-specific SLA
- False Positive Rate per day: <5 per day
- Alert Fatigue Index: <10% dismissal rate

Metrics to Avoid:
- Overall accuracy (meaningless due to class imbalance)
- F1 score without context
- AUC-ROC for extreme imbalance (use AUC-PR instead)

Pre-Production Validation:
- Historical Backtesting: Run on past data with known incidents
- Shadow Mode Deployment: Compare against actual incidents
- Stress Testing: Inject synthetic anomalies
- Red Team Exercises: Evasion testing
- Threshold Calibration: Tune using validation data""",
                ),
                Task(
                    task_id="task_3_4",
                    title="Task 4 — Corrected Technical Summary",
                    description="Engineering-ready system description addressing all concerns.",
                    content="""Revised System Description:

"The anomaly detection system combines statistical process control with machine learning models to monitor operational data, targeting a false positive rate of <5 alerts/day and >95% recall on known incident types. Detection operates with configurable latency (default: 5-minute aggregation windows). The system requires an initial 90-day historical baseline and assumes stable data ingestion with <1% missing values. Human review is mandatory for novel patterns, high-impact alerts, and low-confidence predictions. Continuous monitoring tracks precision, recall, and data drift, with model retraining triggered by sustained performance degradation. Initial deployment covers one operational domain, with expansion contingent on demonstrated reliability over a 6-month evaluation period." """,
                ),
            ],
        ),
    ]
