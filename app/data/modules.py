"""
Module and Task Data Models
Based on task.txt content
"""

from typing import List, Optional, Dict, Any
from dataclasses import dataclass, field


@dataclass
class Task:
    """Represents a task within a module."""

    task_id: str
    title: str
    description: str
    content: Optional[str] = None
    code: Optional[str] = None
    examples: Optional[List[Dict[str, Any]]] = None


@dataclass
class Module:
    """Represents a module with tasks."""

    module_id: str
    title: str
    description: str
    tasks: List[Task] = field(default_factory=list)


class ModuleData:
    """Container for all module data."""

    MODULES: List[Module] = [
        # =========================================================================
        # MODULE 1: Message Classification Using an LLM
        # =========================================================================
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

1. SUPPORT
   - Technical issues, bugs, or product malfunctions
   - Questions about how to use a product or service
   - Requests for help with account access or login problems
   - Troubleshooting inquiries

2. SALES
   - Inquiries about products, services, or pricing
   - Requests for product demonstrations or meetings
   - Questions about availability or features before purchase
   - Lead generation or qualification inquiries

3. QUOTATION
   - Explicit requests for price quotes or formal proposals
   - Questions about bulk pricing or volume discounts
   - Requests for written cost estimates
   - Tender or bid-related communications

4. COMPLAINT_ESCALATION
   - Expressions of dissatisfaction or frustration
   - Threats to escalate to management or legal
   - Reports of service failures or poor experiences
   - Requests to speak with supervisors or managers

5. SUPPLIER
   - Communications from vendors or business partners
   - Invoice or payment-related messages from suppliers
   - Procurement or supply chain inquiries
   - B2B partnership proposals

6. SPAM_IRRELEVANT
   - Unsolicited marketing or promotional content
   - Messages with no clear business purpose
   - Empty, garbled, or nonsensical content
   - Phishing attempts or suspicious links

=== OUTPUT FORMAT ===

You MUST respond with a valid JSON object in this exact format:
{
  "category": "CATEGORY_NAME",
  "confidence": 0.95,
  "reasoning": "Brief explanation of classification decision",
  "alternative_category": "SECOND_BEST_MATCH or null"
}

Constraints:
- category MUST be one of: SUPPORT, SALES, QUOTATION, COMPLAINT_ESCALATION, SUPPLIER, SPAM_IRRELEVANT
- confidence MUST be a decimal between 0.0 and 1.0
- reasoning MUST be 1-2 sentences maximum
- Output ONLY the JSON object, no additional text

Justification: The prompt uses explicit category definitions with concrete examples to reduce ambiguity. The structured JSON output enables programmatic parsing. Including confidence scores allows for threshold-based routing to human review when certainty is low. The alternative_category field provides fallback options for edge cases.""",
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

# Define valid categories as an enum for type safety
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

def build_classification_prompt(message: str, channel: str) -> str:
    system_prompt = \"\"\"[Full system prompt from Task 1]\"\"\"
    user_prompt = f\"\"\"
=== MESSAGE TO CLASSIFY ===
Channel: {channel}
Content: {message}

Please classify this message according to the defined categories.
\"\"\"
    return system_prompt + "\\n" + user_prompt

def simulate_llm_response(prompt: str) -> str:
    if "quote" in prompt.lower() or "price" in prompt.lower():
        return '{"category": "QUOTATION", "confidence": 0.92, "reasoning": "Message explicitly requests pricing information.", "alternative_category": "SALES"}'
    elif "problem" in prompt.lower() or "issue" in prompt.lower():
        return '{"category": "SUPPORT", "confidence": 0.88, "reasoning": "Reports a technical issue requiring assistance.", "alternative_category": null}'
    else:
        return '{"category": "SALES", "confidence": 0.75, "reasoning": "General product inquiry.", "alternative_category": null}'

def parse_llm_output(raw_output: str) -> Tuple[Optional[Dict], Optional[str]]:
    try:
        json_match = re.search(r'\\{[^{}]*\\}', raw_output, re.DOTALL)
        if not json_match:
            return None, "No valid JSON object found"
        parsed = json.loads(json_match.group())
        required_fields = ["category", "confidence", "reasoning"]
        for field in required_fields:
            if field not in parsed:
                return None, f"Missing required field: {field}"
        return parsed, None
    except json.JSONDecodeError as e:
        return None, f"JSON parsing error: {str(e)}"

def classify_message(
    message: str,
    channel: str = "unknown",
    confidence_threshold: float = 0.70,
    require_human_review_below: float = 0.60
) -> ClassificationResult:
    prompt = build_classification_prompt(message, channel)
    raw_output = simulate_llm_response(prompt)
    parsed, error = parse_llm_output(raw_output)
    
    if error:
        return ClassificationResult(
            category=MessageCategory.SPAM_IRRELEVANT,
            confidence=0.0,
            reasoning=f"Classification error: {error}",
            alternative_category=None,
            needs_human_review=True
        )
    
    try:
        category = MessageCategory[parsed["category"]]
    except KeyError:
        return ClassificationResult(
            category=MessageCategory.SPAM_IRRELEVANT,
            confidence=0.0,
            reasoning=f"Invalid category: {parsed['category']}",
            alternative_category=None,
            needs_human_review=True
        )
    
    confidence = float(parsed["confidence"])
    needs_review = confidence < require_human_review_below
    
    alt_cat = None
    if parsed.get("alternative_category"):
        try:
            alt_cat = MessageCategory[parsed["alternative_category"]]
        except KeyError:
            pass
    
    return ClassificationResult(
        category=category,
        confidence=confidence,
        reasoning=parsed["reasoning"],
        alternative_category=alt_cat,
        needs_human_review=needs_review
    )

if __name__ == "__main__":
    test_message = "I need a quote for 500 units"
    result = classify_message(test_message, channel="email")
    print(f"Category: {result.category.value}")
    print(f"Confidence: {result.confidence}")""",
                ),
                Task(
                    task_id="task_1_3",
                    title="Task 3 — Examples",
                    description="Three example messages with their expected structured outputs demonstrating classification in action.",
                    examples=[
                        {
                            "channel": "Email",
                            "message": "I've been trying to log into my account for three days and it keeps saying 'invalid credentials' even though I'm 100% sure my password is correct. This is unacceptable - I need to access my reports for a client meeting tomorrow!",
                            "output": {
                                "category": "COMPLAINT_ESCALATION",
                                "confidence": 0.87,
                                "reasoning": "Reports login failure with explicit frustration and urgency indicators.",
                                "alternative_category": "SUPPORT",
                                "needs_human_review": False,
                            },
                            "rationale": "Strong frustration language ('unacceptable') with time pressure ('tomorrow') elevates this from routine support.",
                        },
                        {
                            "channel": "WhatsApp",
                            "message": "Hi! Saw your product at the trade show. Can you send me pricing for the enterprise plan? We're a team of 50 looking to onboard next quarter.",
                            "output": {
                                "category": "QUOTATION",
                                "confidence": 0.94,
                                "reasoning": "Explicit request for pricing with specific team size and timeline.",
                                "alternative_category": "SALES",
                                "needs_human_review": False,
                            },
                            "rationale": "Clear quotation request with business context (50 users, enterprise plan).",
                        },
                        {
                            "channel": "Web Form",
                            "message": "CONGRATULATIONS! You've been selected for a FREE iPhone 15! Click here to claim: bit.ly/free-iphone-2025 Limited time offer!!!",
                            "output": {
                                "category": "SPAM_IRRELEVANT",
                                "confidence": 0.99,
                                "reasoning": "Classic spam pattern: urgency, free offer, suspicious link, excessive caps.",
                                "alternative_category": None,
                                "needs_human_review": False,
                            },
                            "rationale": "Multiple spam indicators: unsolicited prize, shortened URL, excessive punctuation and caps.",
                        },
                    ],
                    content="""Additional Question: Detecting Performance Degradation

Performance degradation in LLM-based classifiers can be detected through a multi-layered monitoring approach:

1. Confidence Distribution Monitoring
   - Track average confidence dropping below baseline by >10%
   - Monitor increase in "needs human review" flag rate
   - Watch for rising proportion of low-confidence predictions (<0.5)

2. Human Review Sampling
   - Systematic random sampling (5-10%) for manual review
   - Calculate per-category precision and recall
   - Track confusion matrix evolution

3. Input Distribution Analysis
   - Monitor average message length shifts
   - Detect new vocabulary or terminology emergence
   - Track channel mix changes

4. Category Balance Monitoring
   - Track proportion of predictions per category
   - Detect sudden shifts indicating model issues

5. Feedback Loop Integration
   - Log human corrections as ground truth
   - Calculate real-time accuracy
   - Trigger retraining when accuracy drops""",
                ),
            ],
        ),
        # =========================================================================
        # MODULE 2: Mini RAG System
        # =========================================================================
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
                keywords=["support", "hours", "monday", "friday", "8am", "6pm", "schedule", "time", "open"]
            ),
            "DOC_2": Document(
                doc_id="DOC_2",
                content="Quotations are answered within a maximum of 24 business hours.",
                keywords=["quotation", "quote", "answer", "respond", "24", "hours", "business", "time", "response"]
            ),
            "DOC_3": Document(
                doc_id="DOC_3",
                content="Contracts require legal approval before being signed.",
                keywords=["contract", "legal", "approval", "sign", "agreement", "review"]
            )
        }
        
        self.semantic_expansions = {
            "support": ["help", "assistance", "customer service"],
            "quotation": ["quote", "price", "cost", "estimate"],
            "contract": ["agreement", "deal", "sign", "legal document"],
            "hours": ["time", "schedule", "when", "available"]
        }
    
    def calculate_relevance_score(self, question: str, doc: Document) -> float:
        question_lower = question.lower()
        question_words = set(re.findall(r'\\w+', question_lower))
        score = 0.0
        
        keyword_matches = len(set(doc.keywords) & question_words)
        score += keyword_matches * 0.3
        
        for keyword, expansions in self.semantic_expansions.items():
            if keyword in doc.keywords:
                for expansion in expansions:
                    if expansion in question_lower:
                        score += 0.2
        
        if "when" in question_lower and "hours" in doc.content.lower():
            score += 0.4
        if "how long" in question_lower and "hours" in doc.content.lower():
            score += 0.4
        if ("can" in question_lower or "need" in question_lower) and "require" in doc.content.lower():
            score += 0.3
            
        return score
    
    def retrieve_documents(self, question: str, threshold: float = 0.1) -> List[Tuple[Document, float]]:
        scored_docs = []
        for doc_id, doc in self.documents.items():
            score = self.calculate_relevance_score(question, doc)
            if score >= threshold:
                scored_docs.append((doc, score))
        scored_docs.sort(key=lambda x: x[1], reverse=True)
        return scored_docs
    
    def generate_answer(self, question: str, relevant_docs: List[Tuple[Document, float]]) -> str:
        if not relevant_docs:
            return "I don't have information available to answer this question."
        
        if len(relevant_docs) == 1:
            answer = f"Based on our records, {relevant_docs[0][0].content.lower()}"
        else:
            answer_parts = [doc.content for doc, _ in relevant_docs]
            answer = "According to our documentation: " + " Additionally, ".join(answer_parts)
        
        return answer
    
    def answer_question(self, question: str) -> Dict:
        relevant_docs = self.retrieve_documents(question)
        answer = self.generate_answer(question, relevant_docs)
        sources = [doc.doc_id for doc, score in relevant_docs]
        return {"answer": answer, "sources": sources}

_rag_system = MiniRAGSystem()

def answer_question(question: str) -> Dict:
    return _rag_system.answer_question(question)

if __name__ == "__main__":
    test_questions = [
        "When is support available?",
        "How long does it take to get a quote?",
        "Can I sign a contract without approval?"
    ]
    for q in test_questions:
        result = answer_question(q)
        print(f"Q: {q}")
        print(f"A: {result['answer']}")
        print(f"Sources: {result['sources']}")
        print("---")""",
                ),
                Task(
                    task_id="task_2_2",
                    title="Task 2 — Explanation",
                    description="Document relevance determination and hallucination prevention strategy explanation.",
                    content="""Document Relevance Determination

The system uses a multi-signal scoring approach combining:

1. Keyword Overlap (30% weight):
   - Direct word matching between question tokens and pre-defined document keywords
   - Catches explicit mentions (e.g., "support" in question matching DOC_1 keywords)

2. Semantic Expansion (20% weight):
   - Recognizes synonyms and related terms
   - A question about "pricing" will match "quotation" document

3. Question-Type Detection (40% weight):
   - Identifies question patterns (when, how long, can I)
   - Boosts scores for documents that answer that question type

This heuristic approach works well for small, curated knowledge bases. The scoring threshold (0.1 by default) filters out low-relevance matches while preserving recall.

---

Hallucination Prevention Strategy

The system implements strict source grounding:

1. Answer Generation Constraint:
   - Only produces output derived from retrieved document content
   - No external knowledge incorporated

2. Explicit Fallback:
   - Returns clear "I don't have information available" message
   - Does not attempt to answer when no docs match

3. Source Attribution:
   - Every answer includes source document IDs
   - Enables users to verify information

4. No Extrapolation:
   - Does not synthesize new information beyond sources

5. Document-Only Content:
   - Uses exact content from documents
   - Avoids creative reformulation

---

Additional Question: Scaling to 100,000 Documents

1. Vector Embeddings with Proper Vector Database
   - Use dense embeddings (OpenAI text-embedding-3-small)
   - Store in Pinecone, Weaviate, Milvus, or pgvector
   - Enable O(log n) similarity search with ANN algorithms

2. Chunking Strategy
   - Split documents into 500-1000 token chunks with overlap
   - Implement hierarchical chunking for sections

3. Retrieval Optimization
   - Hybrid search: vector + BM25 lexical
   - Reranking with cross-encoder model
   - Metadata filtering

4. Pipeline Architecture
   Question → Embedding → Vector Search → Reranking → Context → LLM → Response
                              ↗ (parallel BM25)

5. Cost Management
   - Smaller models for initial retrieval
   - Quantized embeddings
   - Query caching with TTL""",
                ),
            ],
        ),
        # =========================================================================
        # MODULE 3: Technical Design Review: Anomaly Detection System
        # =========================================================================
        Module(
            module_id="module_3",
            title="Module 3 — Technical Design Review: Anomaly Detection System",
            description="Critical evaluation and improvement of an LLM-generated system design for production deployment, addressing real-world operational concerns.",
            tasks=[
                Task(
                    task_id="task_3_1",
                    title="Task 1 — Structured Technical Review",
                    description="Identify critical concerns in the initial system design draft.",
                    content="""Initial Draft (LLM-Generated):
"The anomaly detection system uses machine learning models to monitor operational data in real time. It learns normal behavior patterns and automatically detects anomalies with high accuracy and minimal false positives. The system is scalable, requires little human intervention, and can be deployed across multiple operational domains."

---

Key Concerns Identified:

1. Data Assumptions and Stability
   - Concern: Undefined data quality requirements
   - The proposal assumes data is available, clean, and representative
   - Operational data suffers from: missing values, sensor failures, delayed ingestion, format inconsistencies
   - Without data quality monitoring, model learns from corrupted data

2. Modeling Approach
   - Concern: Algorithm choice is unspecified
   - "Machine learning models" is too vague
   - Different anomaly types require different approaches:
     - Point anomalies vs. contextual anomalies vs. collective anomalies
   - Unsupervised vs. supervised have different failure modes

3. Evaluation and Metrics
   - Concern: "High accuracy" is meaningless for anomaly detection
   - Anomaly detection is inherently imbalanced
   - A model predicting "normal" achieves 99%+ accuracy while detecting zero anomalies
   - Real metrics: precision, recall, F1, business-specific costs

4. Production Deployment Realism
   - Concern: "Real-time" without latency specifications
   - Is requirement 100ms, 1 second, or 1 minute?
   - What happens during traffic spikes?
   - Alert volume can overwhelm operations teams

5. Monitoring and Long-term Maintenance
   - Concern: No mention of concept drift or retraining
   - Operational patterns change over time
   - Proposal lacks: drift detection, retraining triggers, model versioning
   - "Little human intervention" ignores essential maintenance role

6. Human Oversight and Operational Risk
   - Concern: Absence of governance and escalation paths
   - Who reviews alerts?
   - How distinguish true anomalies from false positives?
   - Creates operational risk without review loops""",
                ),
                Task(
                    task_id="task_3_2",
                    title="Task 2 — Improved System Design",
                    description="Recommended hybrid approach combining statistical methods with machine learning.",
                    content="""Recommended Anomaly Detection Approach

Hybrid approach combining:

1. Statistical Baseline
   - Use SPC methods: CUSUM or EWMA for mean shifts and trend changes
   - Interpretable, well-understood, minimal training data required

2. Unsupervised ML Layer
   - Apply isolation forest or one-class SVM for novel anomalies
   - Works well when labeled anomaly data is scarce

3. Domain-Specific Rules
   - Encode business knowledge as hard rules
   - Example: "transaction value > 3x historical max" = alert
   - Provides guaranteed detection for known risk patterns

Rationale: Statistical methods are robust and interpretable. Unsupervised ML captures unknown patterns. Rules ensure critical scenarios are never missed. Defense-in-depth approach.

---

Critical Data Characteristics

1. Temporal Consistency
   - Timestamps must be accurate and consistent
   - Time zones and daylight savings handled correctly

2. Sufficient Historical Baseline
   - At least 2-3 full seasonal cycles to establish normal patterns

3. Known Change Points
   - Document system changes, deployments, business events

4. Clear Definition of "Normal"
   - Explicitly document expected behavior per operational domain

5. Labeled Incident History
   - Past anomalies with outcomes for validation

---

Mandatory Human Review Points

| Scenario | Reason for Human Review |
|----------|------------------------|
| Novel anomaly patterns | No precedent; human judgment needed |
| High-impact alerts | Critical operations/revenue require confirmation |
| Model confidence below threshold | Uncertain predictions should not auto-respond |
| Alerts coinciding with known events | Avoid false alarms from deployments |
| Pattern changes in monitored data | Drift detection requires human assessment |""",
                ),
                Task(
                    task_id="task_3_3",
                    title="Task 3 — Evaluation & Validation Strategy",
                    description="Metrics to use and pre-production validation strategy.",
                    content="""Metrics to Use

| Metric | Purpose | Target |
|--------|---------|--------|
| Precision@k | Of top k alerts, how many are true anomalies | >80% for top 10 daily |
| Recall on known incidents | Detection rate for labeled historical anomalies | >95% for critical |
| Mean Time to Detection (MTTD) | Average delay between anomaly start and alert | Domain-specific SLA |
| False Positive Rate per day | Alerts requiring review that are not anomalies | <5 per day |
| Alert Fatigue Index | Ratio of dismissed/ignored alerts | <10% dismissal rate |

---

Metrics to Avoid

1. Overall Accuracy
   - Meaningless due to class imbalance

2. F1 Score without Context
   - Treats false positives and false negatives equally

3. AUC-ROC for Extreme Imbalance
   - Can be misleadingly high
   - Use AUC-PR instead

---

Pre-Production Validation Strategy

1. Historical Backtesting
   - Run system on past data with known incidents
   - Measure detection rate and false positive volume

2. Shadow Mode Deployment
   - Run in production without generating alerts
   - Compare outputs against actual incidents

3. Stress Testing
   - Inject synthetic anomalies into test data streams
   - Verify detection under various conditions

4. Red Team Exercises
   - Have domain experts attempt to create anomalies that evade detection

5. Threshold Calibration
   - Tune alert thresholds using labeled validation data
   - Achieve desired precision/recall tradeoff

---

Post-Deployment Monitoring Approach

1. Alert Outcome Tracking
   - Log every alert with human disposition
   - Build feedback dataset

2. Daily/Weekly Metrics Dashboard
   - Track precision, alert volume, MTTD trends

3. Drift Detection
   - Monitor input data distributions
   - Monitor model score distributions

4. Regular Model Audits
   - Quarterly review of model performance
   - Retraining decision criteria

5. Incident Post-Mortems
   - Root cause analysis for missed anomalies
   - Update system accordingly""",
                ),
                Task(
                    task_id="task_3_4",
                    title="Task 4 — Corrected Technical Summary",
                    description="Engineering-ready system description addressing all concerns.",
                    content="""Revised System Description (Engineering-Ready):

"The anomaly detection system combines statistical process control with machine learning models to monitor operational data, targeting a false positive rate of <5 alerts/day and >95% recall on known incident types. Detection operates with configurable latency (default: 5-minute aggregation windows). The system requires an initial 90-day historical baseline and assumes stable data ingestion with <1% missing values. Human review is mandatory for novel patterns, high-impact alerts, and low-confidence predictions. Continuous monitoring tracks precision, recall, and data drift, with model retraining triggered by sustained performance degradation. Initial deployment covers one operational domain, with expansion contingent on demonstrated reliability over a 6-month evaluation period."

---

Key Improvements from Original:

1. ✅ Specific False Positive Target: <5 alerts/day
2. ✅ Specific Recall Target: >95% for known incidents
3. ✅ Concrete Latency: 5-minute aggregation windows
4. ✅ Data Requirements: 90-day baseline, <1% missing values
5. ✅ Human Review Mandates: Novel patterns, high-impact, low-confidence
6. ✅ Monitoring Strategy: Precision, recall, drift tracking
7. ✅ Retraining Triggers: Sustained performance degradation
8. ✅ Phased Deployment: One domain, 6-month evaluation""",
                ),
            ],
        ),
    ]

    @staticmethod
    def get_all_modules() -> List[Dict[str, Any]]:
        """Get all modules as dictionaries."""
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
    def get_module(module_id: str) -> Optional[Dict[str, Any]]:
        """Get a specific module by ID."""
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
    def get_task(module_id: str, task_id: str) -> Optional[Dict[str, Any]]:
        """Get a specific task by module and task ID."""
        for m in ModuleData.MODULES:
            if m.module_id == module_id:
                for t in m.tasks:
                    if t.task_id == task_id:
                        return {
                            "module_title": m.title,
                            "module_description": m.description,
                            "task_id": t.task_id,
                            "title": t.title,
                            "description": t.description,
                            "content": t.content,
                            "code": t.code,
                            "examples": t.examples,
                        }
        return None
