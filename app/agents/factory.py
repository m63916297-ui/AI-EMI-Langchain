import os
from typing import Optional
from langchain_core.messages import BaseMessage, HumanMessage, SystemMessage
from langchain_openai import ChatOpenAI
from langchain.agents import AgentExecutor, create_openai_functions_agent
from langchain.prompts import ChatPromptTemplate, MessagesPlaceholder
from app.agents.tools import create_agent_tools


class MockLLM:
    """Mock LLM for when no API key is available."""

    def __init__(self, model: str = "gpt-4", temperature: float = 0.7, **kwargs):
        self.model = model
        self.temperature = temperature

    def invoke(self, input):
        from langchain_core.outputs import LLMResult

        return LLMResult(generations=[[]])

    def __call__(self, prompt):
        return self.invoke(prompt)


class AgentFactory:
    """Factory for creating specialized LangChain agents."""

    def __init__(
        self,
        model_name: str = "gpt-4",
        temperature: float = 0.7,
        api_key: Optional[str] = None,
    ):
        self.model_name = model_name
        self.temperature = temperature

        if api_key:
            os.environ["OPENAI_API_KEY"] = api_key
            self.llm = ChatOpenAI(
                model=model_name, temperature=temperature, streaming=True
            )
            self.use_llm = True
        else:
            api_key = os.environ.get("OPENAI_API_KEY")
            if api_key:
                self.llm = ChatOpenAI(
                    model=model_name, temperature=temperature, streaming=True
                )
                self.use_llm = True
            else:
                self.llm = None
                self.use_llm = False

    def create_agent(self, agent_type: str, system_prompt: str) -> AgentExecutor:
        """
        Create a LangChain agent with tools.

        Args:
            agent_type: Type of agent (orchestrator, classifier, rag, reviewer)
            system_prompt: System prompt for the agent

        Returns:
            Configured AgentExecutor
        """
        tools = create_agent_tools(agent_type)

        prompt = ChatPromptTemplate.from_messages(
            [
                SystemMessage(content=system_prompt),
                MessagesPlaceholder(variable_name="chat_history", optional=True),
                HumanMessage(content="{input}"),
                MessagesPlaceholder(variable_name="agent_scratchpad"),
            ]
        )

        if self.use_llm and self.llm:
            agent = create_openai_functions_agent(
                llm=self.llm, tools=tools, prompt=prompt
            )

            return AgentExecutor(
                agent=agent,
                tools=tools,
                verbose=True,
                max_iterations=5,
                handle_parsing_errors=True,
            )
        else:
            from langchain.agents import Tool
            from langchain.schema import AgentAction, AgentFinish

            def mock_agent_func(query):
                return "Demo mode: Please configure OPENAI_API_KEY to use full agent capabilities."

            mock_agent = Tool(
                name="MockAgent",
                func=mock_agent_func,
                description="Mock agent for demo mode",
            )

            return AgentExecutor(
                agent=mock_agent,
                tools=tools,
                verbose=False,
                max_iterations=1,
            )

    def create_orchestrator(self) -> AgentExecutor:
        """Create the main orchestrator agent."""
        system_prompt = """You are the Orchestrator Agent for the AI Systems Assessment platform.

Your responsibilities:
1. Route user queries to the appropriate specialized agent
2. Provide information about modules and tasks
3. Coordinate responses from different agents
4. Aggregate results when multiple agents are involved

Available agents:
- ClassificationAgent: Handles message classification tasks
- RAGSpecialist: Handles document retrieval and question answering
- ReviewerAgent: Handles technical design reviews

Always be helpful, clear, and concise in your responses."""

        return self.create_agent("orchestrator", system_prompt)

    def create_classifier_agent(self) -> AgentExecutor:
        """Create the message classification agent."""
        system_prompt = """You are the Classification Agent specialized in message classification.

Your expertise:
- Classifying business messages into categories: SUPPORT, SALES, QUOTATION, COMPLAINT_ESCALATION, SUPPLIER, SPAM_IRRELEVANT
- Analyzing message content and context
- Providing confidence scores and reasoning
- Detecting potential performance degradation in classifiers

Use the simulate_classification tool to demonstrate classification."""

        return self.create_agent("classifier", system_prompt)

    def create_rag_agent(self) -> AgentExecutor:
        """Create the RAG specialist agent."""
        system_prompt = """You are the RAG Specialist for the AI Systems Assessment platform.

Your expertise:
- Retrieving relevant documents from the knowledge base
- Generating answers strictly from retrieved documents
- Providing source citations
- Preventing hallucinations by grounding responses in sources

Knowledge Base:
- DOC_1: Support hours are Monday to Friday from 8am to 6pm.
- DOC_2: Quotations are answered within a maximum of 24 business hours.
- DOC_3: Contracts require legal approval before being signed.

Always cite your sources and avoid speculation."""

        return self.create_agent("rag", system_prompt)

    def create_reviewer_agent(self) -> AgentExecutor:
        """Create the technical review agent."""
        system_prompt = """You are the Reviewer Agent specialized in technical design review.

Your expertise:
- Evaluating system designs for production readiness
- Identifying concerns and gaps in technical specifications
- Recommending improvements
- Validating metrics and evaluation strategies

Provide detailed, constructive feedback with actionable recommendations."""

        return self.create_agent("reviewer", system_prompt)


class AgentManager:
    """Manager for handling multi-agent interactions."""

    def __init__(self, factory: AgentFactory):
        self.factory = factory
        self.agents = {
            "orchestrator": factory.create_orchestrator(),
            "classifier": factory.create_classifier_agent(),
            "rag": factory.create_rag_agent(),
            "reviewer": factory.create_reviewer_agent(),
        }

    def get_agent(self, agent_type: str) -> AgentExecutor:
        """Get an agent by type."""
        return self.agents.get(agent_type)

    def route_and_execute(self, query: str) -> dict:
        """
        Route query to appropriate agent and execute.

        Args:
            query: User query

        Returns:
            Execution result
        """
        from app.agents.tools import route_query

        route = route_query.invoke(query)
        target = route["target_agent"]

        if target == "orchestrator":
            agent = self.agents["orchestrator"]
        elif target == "classifier":
            agent = self.agents["classifier"]
        elif target == "rag":
            agent = self.agents["rag"]
        elif target == "reviewer":
            agent = self.agents["reviewer"]
        else:
            agent = self.agents["orchestrator"]

        try:
            result = agent.invoke({"input": query})
            return {
                "success": True,
                "agent": target,
                "result": result["output"],
                "routing": route,
            }
        except Exception as e:
            return {
                "success": False,
                "agent": target,
                "error": str(e),
                "routing": route,
            }
