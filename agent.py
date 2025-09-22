"""
LangGraph agent with OpenAI model and function calling capabilities.
"""
import os
from typing import Annotated, Sequence, TypedDict
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage, ToolMessage
from langchain_openai import ChatOpenAI
from langchain_core.tools import tool
from langgraph.graph import StateGraph, END
from langgraph.prebuilt import ToolNode
from langgraph.graph.message import add_messages
from dotenv import load_dotenv

# Import and rebuild models to fix Pydantic issues
try:
    from langchain_openai import ChatOpenAI
    ChatOpenAI.model_rebuild()
except Exception:
    pass

from functions import get_weather, search_knowledge_base

# Load environment variables
load_dotenv()

# Define the state for our agent
class AgentState(TypedDict):
    messages: Annotated[Sequence[BaseMessage], add_messages]


# Convert our functions to LangChain tools
@tool
def weather_tool(location: str = "New York") -> str:
    """Get the most recent weather information for a given location."""
    return get_weather(location)


@tool  
def knowledge_search_tool(query: str, top_k: int = 3) -> str:
    """Search the knowledge base for relevant information using semantic search."""
    return search_knowledge_base(query, top_k)


class WeatherRAGAgent:
    """A LangGraph agent that can get weather data and search a knowledge base."""
    
    def __init__(self, openai_api_key: str = None):
        """
        Initialize the agent.
        
        Args:
            openai_api_key (str): OpenAI API key. If None, will try to get from environment.
        """
        if openai_api_key:
            os.environ["OPENAI_API_KEY"] = openai_api_key
        elif not os.getenv("OPENAI_API_KEY"):
            raise ValueError("OpenAI API key must be provided either as parameter or OPENAI_API_KEY environment variable")
        
        # Initialize the OpenAI model with function calling
        try:
            self.model = ChatOpenAI(
                model="gpt-4o-mini",
                temperature=0,
                api_key=os.getenv("OPENAI_API_KEY")
            )
        except Exception as e:
            # Try alternative initialization
            self.model = ChatOpenAI(
                model="gpt-3.5-turbo",
                temperature=0,
                openai_api_key=os.getenv("OPENAI_API_KEY")
            )
        
        # Bind tools to the model
        self.tools = [weather_tool, knowledge_search_tool]
        self.model_with_tools = self.model.bind_tools(self.tools)
        
        # Create the graph
        self.graph = self._create_graph()
    
    def _create_graph(self):
        """Create the LangGraph workflow."""
        workflow = StateGraph(AgentState)
        
        # Add nodes
        workflow.add_node("agent", self._call_model)
        workflow.add_node("tools", ToolNode(self.tools))
        
        # Add edges
        workflow.set_entry_point("agent")
        workflow.add_conditional_edges(
            "agent",
            self._should_continue,
            {
                "continue": "tools",
                "end": END,
            },
        )
        workflow.add_edge("tools", "agent")
        
        return workflow.compile()
    
    def _call_model(self, state: AgentState):
        """Call the model with the current state."""
        messages = state["messages"]
        response = self.model_with_tools.invoke(messages)
        return {"messages": [response]}
    
    def _should_continue(self, state: AgentState):
        """Determine whether to continue or end the conversation."""
        messages = state["messages"]
        last_message = messages[-1]
        
        # If there are tool calls, continue to execute them
        if hasattr(last_message, 'tool_calls') and last_message.tool_calls:
            return "continue"
        else:
            return "end"
    
    def run(self, message: str) -> str:
        """
        Run the agent with a given message.
        
        Args:
            message (str): The user message to process.
            
        Returns:
            str: The agent's response.
        """
        # Create initial state
        initial_state = {
            "messages": [HumanMessage(content=message)]
        }
        
        # Run the graph
        result = self.graph.invoke(initial_state)
        
        # Get the final response
        final_message = result["messages"][-1]
        if isinstance(final_message, AIMessage):
            return final_message.content
        else:
            return str(final_message.content)
    
    def stream_run(self, message: str):
        """
        Run the agent with streaming output.
        
        Args:
            message (str): The user message to process.
            
        Yields:
            dict: Stream of execution steps.
        """
        initial_state = {
            "messages": [HumanMessage(content=message)]
        }
        
        for output in self.graph.stream(initial_state):
            yield output


def create_agent(openai_api_key: str = None) -> WeatherRAGAgent:
    """
    Factory function to create a new agent instance.
    
    Args:
        openai_api_key (str): OpenAI API key.
        
    Returns:
        WeatherRAGAgent: Configured agent instance.
    """
    return WeatherRAGAgent(openai_api_key)
