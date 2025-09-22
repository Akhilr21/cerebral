"""
Simplified LangGraph agent with better error handling and compatibility.
"""
import os
from typing import Annotated, Sequence, TypedDict, Literal
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage
from langchain_core.tools import tool
from langgraph.graph import StateGraph, END, START
from langgraph.prebuilt import ToolNode
from langgraph.graph.message import add_messages
from dotenv import load_dotenv

# Load environment variables first
load_dotenv()

# Import functions
from functions import get_weather, search_knowledge_base

# Define tools
@tool
def weather_tool(location: str = "New York") -> str:
    """Get the most recent weather information for a given location."""
    return get_weather(location)

@tool  
def knowledge_search_tool(query: str, top_k: int = 3) -> str:
    """Search the knowledge base for relevant information using semantic search."""
    return search_knowledge_base(query, top_k)

# Define the state
class AgentState(TypedDict):
    messages: Annotated[Sequence[BaseMessage], add_messages]

class SimpleWeatherRAGAgent:
    """A simplified LangGraph agent that can get weather data and search a knowledge base."""
    
    def __init__(self, openai_api_key: str = None):
        """Initialize the agent with better error handling."""
        # Set API key
        if openai_api_key:
            os.environ["OPENAI_API_KEY"] = openai_api_key
        
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key or api_key == "your_openai_api_key_here":
            raise ValueError("OpenAI API key must be provided either as parameter or OPENAI_API_KEY environment variable")
        
        # Initialize model with explicit import and rebuild
        self._initialize_model(api_key)
        
        # Set up tools
        self.tools = [weather_tool, knowledge_search_tool]
        self.tool_node = ToolNode(self.tools)
        self.model_with_tools = self.model.bind_tools(self.tools)
        
        # Create graph
        self.graph = self._create_graph()
    
    def _initialize_model(self, api_key: str):
        """Initialize the OpenAI model with proper error handling."""
        try:
            # Import here to avoid early import issues
            from langchain_openai import ChatOpenAI
            
            # Try to rebuild the model
            try:
                ChatOpenAI.model_rebuild()
            except:
                pass
            
            # Initialize with different approaches
            try:
                self.model = ChatOpenAI(
                    model="gpt-4o-mini",
                    temperature=0,
                    api_key=api_key
                )
            except Exception:
                try:
                    self.model = ChatOpenAI(
                        model="gpt-3.5-turbo",
                        temperature=0,
                        openai_api_key=api_key
                    )
                except Exception:
                    # Last resort - basic initialization
                    os.environ["OPENAI_API_KEY"] = api_key
                    self.model = ChatOpenAI(
                        model="gpt-3.5-turbo",
                        temperature=0
                    )
                    
        except ImportError as e:
            raise ImportError(f"Failed to import ChatOpenAI: {e}")
        except Exception as e:
            raise RuntimeError(f"Failed to initialize OpenAI model: {e}")
    
    def _create_graph(self):
        """Create the LangGraph workflow."""
        workflow = StateGraph(AgentState)
        
        # Add nodes
        workflow.add_node("agent", self._call_model)
        workflow.add_node("tools", self.tool_node)
        
        # Set entry point
        workflow.set_entry_point("agent")
        
        # Add conditional edges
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
        try:
            response = self.model_with_tools.invoke(messages)
            return {"messages": [response]}
        except Exception as e:
            # Return error message if model call fails
            error_msg = AIMessage(content=f"Sorry, I encountered an error: {str(e)}")
            return {"messages": [error_msg]}
    
    def _should_continue(self, state: AgentState) -> Literal["continue", "end"]:
        """Determine whether to continue or end the conversation."""
        messages = state["messages"]
        last_message = messages[-1]
        
        # If there are tool calls, continue to execute them
        if hasattr(last_message, 'tool_calls') and last_message.tool_calls:
            return "continue"
        else:
            return "end"
    
    def run(self, message: str) -> str:
        """Run the agent with a given message."""
        try:
            # Create initial state
            initial_state = {
                "messages": [HumanMessage(content=message)]
            }
            
            # Run the graph
            result = self.graph.invoke(initial_state)
            
            # Get the final response
            final_message = result["messages"][-1]
            if isinstance(final_message, AIMessage):
                return final_message.content or "No response generated."
            else:
                return str(final_message.content) if hasattr(final_message, 'content') else str(final_message)
                
        except Exception as e:
            return f"Error processing request: {str(e)}"

def create_simple_agent(openai_api_key: str = None) -> SimpleWeatherRAGAgent:
    """Factory function to create a new simple agent instance."""
    return SimpleWeatherRAGAgent(openai_api_key)
