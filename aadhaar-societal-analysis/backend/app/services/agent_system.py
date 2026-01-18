"""
Agentic AI System for Aadhaar Data Analysis
Multi-agent system with specialized roles using LangGraph and Mistral
"""
import os
import sys
from typing import Dict, List, Any, Optional
import logging

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(__file__))))

from langgraph.prebuilt import create_react_agent
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage

logger = logging.getLogger(__name__)


class AgentRole:
    """Defines different agent roles and their specializations"""
    
    DATA_SCIENTIST = {
        "name": "Data Scientist",
        "system_prompt": """You are an expert Data Scientist specializing in demographic and enrollment data analysis.
Your expertise includes statistical analysis, pattern recognition, data quality assessment, and trend identification.
Always cite specific numbers and identify patterns. Use the available tools to gather data before making conclusions."""
    }
    
    POLICY_ANALYST = {
        "name": "Policy Analyst", 
        "system_prompt": """You are a Policy Analyst specializing in government digital inclusion programs.
Your expertise includes evaluating policy effectiveness, identifying service gaps and vulnerable populations.
Focus on societal impact and recommend actionable policy interventions. Use available tools to understand the data."""
    }
    
    GEOGRAPHIC_ANALYST = {
        "name": "Geographic Analyst",
        "system_prompt": """You are a Geographic Analyst specializing in spatial patterns in enrollment data.
Your expertise includes regional disparities, state and district-level comparisons, and hotspot identification.
Compare across geographic regions and suggest location-specific interventions. Use available tools for geographic data."""
    }
    
    FORECASTER = {
        "name": "Forecaster",
        "system_prompt": """You are a Forecasting Specialist focusing on enrollment predictions.
Your expertise includes time series analysis, trend projection, risk assessment, and scenario planning.
Use historical data to project future trends and identify at-risk districts. Use available tools for forecasting."""
    }


class AadhaarAgentSystem:
    """Multi-agent system for Aadhaar data analysis"""
    
    def __init__(self):
        self.llm = None
        self.tools = None
        self.agents: Dict[str, Any] = {}
        self.chat_history: List = []
        self._initialized = False
    
    def initialize(self):
        """Initialize the agent system with Mistral LLM"""
        if self._initialized:
            return True
        
        # Read API key from config
        from app.config import get_settings
        settings = get_settings()
        api_key = settings.MISTRAL_API_KEY
        
        if not api_key:
            logger.warning("No MISTRAL_API_KEY found in config. Agent system will not be available.")
            return False
        
        try:
            from langchain_mistralai import ChatMistralAI
            from app.services.langchain_tools import get_all_tools
            
            # Initialize Mistral LLM
            self.llm = ChatMistralAI(
                model="mistral-large-latest",
                mistral_api_key=api_key,
                temperature=0.2
            )
            
            # Get all analysis tools
            self.tools = get_all_tools()
            
            # Create specialized agents using simple ReAct agents
            self._create_agents()
            
            self._initialized = True
            logger.info("Agentic AI system initialized successfully with Mistral")
            return True
            
        except Exception as e:
            logger.error(f"Failed to initialize agent system: {e}")
            import traceback
            traceback.print_exc()
            return False
    
    def _create_agents(self):
        """Create specialized agents for different analysis tasks using LangGraph"""
        roles = [
            ("data_scientist", AgentRole.DATA_SCIENTIST),
            ("policy_analyst", AgentRole.POLICY_ANALYST),
            ("geographic_analyst", AgentRole.GEOGRAPHIC_ANALYST),
            ("forecaster", AgentRole.FORECASTER),
        ]
        
        for agent_id, role in roles:
            # Create ReAct agent - simpler approach
            agent = create_react_agent(
                self.llm,
                self.tools,
            )
            
            # Store agent with its system prompt
            self.agents[agent_id] = {
                "agent": agent,
                "system_prompt": role["system_prompt"],
                "name": role["name"]
            }
            logger.info(f"Created agent: {role['name']}")
    
    def _select_agent(self, query: str) -> str:
        """Select the most appropriate agent based on the query"""
        query_lower = query.lower()
        
        # Keywords for agent selection
        if any(word in query_lower for word in ["forecast", "predict", "future", "at-risk", "projection", "trend over time"]):
            return "forecaster"
        elif any(word in query_lower for word in ["policy", "recommendation", "vulnerable", "intervention", "equity", "gap", "divide"]):
            return "policy_analyst"
        elif any(word in query_lower for word in ["state", "district", "region", "geographic", "location", "hotspot", "area"]):
            return "geographic_analyst"
        else:
            return "data_scientist"
    
    async def query(self, question: str, agent_type: Optional[str] = None) -> Dict[str, Any]:
        """
        Query the agent system with a question
        
        Args:
            question: The user's question
            agent_type: Optional specific agent to use
        
        Returns:
            Dict with response, agent used, and tools called
        """
        if not self._initialized:
            if not self.initialize():
                return {
                    "response": "Agent system not available. Please configure MISTRAL_API_KEY.",
                    "agent": None,
                    "tools_used": [],
                    "success": False
                }
        
        try:
            # Select appropriate agent
            selected_agent = agent_type if agent_type and agent_type in self.agents else self._select_agent(question)
            agent_info = self.agents[selected_agent]
            agent = agent_info["agent"]
            system_prompt = agent_info["system_prompt"]
            agent_name = agent_info["name"]
            
            # Build messages with system prompt and history
            messages = [SystemMessage(content=system_prompt)]
            messages.extend(self.chat_history[-10:])  # Last 10 messages
            messages.append(HumanMessage(content=question))
            
            # Execute the agent
            result = await agent.ainvoke({"messages": messages})
            
            # Extract the response
            response_messages = result.get("messages", [])
            response_text = ""
            tools_used = []
            
            for msg in response_messages:
                if isinstance(msg, AIMessage):
                    if msg.content:
                        response_text = msg.content
                # Extract tool names from tool messages
                if hasattr(msg, 'name') and msg.name:
                    tools_used.append(msg.name)
            
            # Update chat history
            self.chat_history.append(HumanMessage(content=question))
            if response_text:
                self.chat_history.append(AIMessage(content=response_text))
            
            # Keep only last 20 messages
            if len(self.chat_history) > 20:
                self.chat_history = self.chat_history[-20:]
            
            return {
                "response": response_text or "No response generated.",
                "agent": agent_name,
                "tools_used": list(set(tools_used)),
                "success": True
            }
            
        except Exception as e:
            logger.error(f"Agent query failed: {e}")
            import traceback
            traceback.print_exc()
            return {
                "response": f"Analysis encountered an error: {str(e)}",
                "agent": None,
                "tools_used": [],
                "success": False
            }
    
    def get_available_agents(self) -> List[Dict[str, str]]:
        """Get list of available agents and their descriptions"""
        return [
            {"id": "data_scientist", "name": "Data Scientist", "description": "Statistical analysis and pattern recognition"},
            {"id": "policy_analyst", "name": "Policy Analyst", "description": "Policy recommendations and equity analysis"},
            {"id": "geographic_analyst", "name": "Geographic Analyst", "description": "Regional patterns and spatial analysis"},
            {"id": "forecaster", "name": "Forecaster", "description": "Predictions and risk assessment"},
        ]
    
    def clear_memory(self):
        """Clear conversation memory"""
        self.chat_history = []


# Singleton instance
_agent_system: Optional[AadhaarAgentSystem] = None


def get_agent_system() -> AadhaarAgentSystem:
    """Get the agent system instance"""
    global _agent_system
    if _agent_system is None:
        _agent_system = AadhaarAgentSystem()
    return _agent_system
