"""
Direct OpenAI agent implementation without LangChain ChatOpenAI to avoid Pydantic issues.
"""
import os
import json
import time
from typing import Dict, List, Any, Optional
from dotenv import load_dotenv

# Import tracking system
try:
    from agent_tracker import get_global_tracker, set_global_tracker, AgentTracker
    TRACKING_AVAILABLE = True
except ImportError:
    TRACKING_AVAILABLE = False
    get_global_tracker = lambda: None
    set_global_tracker = lambda x: None
    AgentTracker = None
from functions import (
    get_weather, 
    search_knowledge_base,
    analyze_data_with_specialist,
    generate_business_insights,
    create_content_with_specialist,
    summarize_with_specialist
)

# Load environment variables
load_dotenv()

try:
    import openai
except ImportError:
    print("Installing openai package...")
    import subprocess
    subprocess.check_call(["pip", "install", "openai"])
    import openai


class DirectWeatherRAGAgent:
    """A direct OpenAI agent that can get weather data and search a knowledge base."""
    
    def __init__(self, openai_api_key: str = None):
        """Initialize the agent with direct OpenAI client."""
        # Set API key
        if openai_api_key:
            self.api_key = openai_api_key
        else:
            self.api_key = os.getenv("OPENAI_API_KEY")
        
        if not self.api_key or self.api_key == "your_openai_api_key_here":
            raise ValueError("OpenAI API key must be provided either as parameter or OPENAI_API_KEY environment variable")
        
        # Initialize OpenAI client
        self.client = openai.OpenAI(api_key=self.api_key)
        
        # Define available functions
        self.functions = [
            {
                "name": "get_weather",
                "description": "Get the most recent weather information for a given location",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "location": {
                            "type": "string",
                            "description": "The location to get weather for",
                            "default": "New York"
                        }
                    },
                    "required": []
                }
            },
            {
                "name": "search_knowledge_base",
                "description": "Search the knowledge base for relevant information using semantic search",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "query": {
                            "type": "string",
                            "description": "The search query"
                        },
                        "top_k": {
                            "type": "integer",
                            "description": "Number of top results to return",
                            "default": 3
                        }
                    },
                    "required": ["query"]
                }
            },
            {
                "name": "analyze_data_with_specialist",
                "description": "Call the Data Analyst specialist agent to perform comprehensive data analysis with statistical insights and recommendations",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "query": {
                            "type": "string",
                            "description": "The analysis question or request"
                        },
                        "data_context": {
                            "type": "string",
                            "description": "Optional context about the data being analyzed"
                        }
                    },
                    "required": ["query"]
                }
            },
            {
                "name": "generate_business_insights",
                "description": "Call the Data Analyst specialist agent to generate business insights and strategic recommendations",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "topic": {
                            "type": "string",
                            "description": "The business topic to analyze"
                        },
                        "metrics": {
                            "type": "string",
                            "description": "Optional comma-separated list of metrics to focus on"
                        }
                    },
                    "required": ["topic"]
                }
            },
            {
                "name": "create_content_with_specialist",
                "description": "Call the Creative Writer specialist agent to generate engaging, well-structured content",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "request": {
                            "type": "string",
                            "description": "The writing request or content description"
                        },
                        "style": {
                            "type": "string",
                            "description": "Writing style: professional, casual, creative, technical",
                            "default": "professional"
                        },
                        "length": {
                            "type": "string",
                            "description": "Content length: short, medium, long",
                            "default": "medium"
                        }
                    },
                    "required": ["request"]
                }
            },
            {
                "name": "summarize_with_specialist",
                "description": "Call the Creative Writer specialist agent to create an engaging summary of provided content",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "content": {
                            "type": "string",
                            "description": "The content to summarize"
                        },
                        "style": {
                            "type": "string",
                            "description": "Summary style: executive, technical, casual",
                            "default": "executive"
                        }
                    },
                    "required": ["content"]
                }
            }
        ]
        
        # Function mapping
        self.function_map = {
            "get_weather": get_weather,
            "search_knowledge_base": search_knowledge_base,
            "analyze_data_with_specialist": analyze_data_with_specialist,
            "generate_business_insights": generate_business_insights,
            "create_content_with_specialist": create_content_with_specialist,
            "summarize_with_specialist": summarize_with_specialist
        }
    
    def _execute_function(self, function_name: str, arguments: Dict[str, Any]) -> str:
        """Execute a function call."""
        try:
            if function_name in self.function_map:
                func = self.function_map[function_name]
                result = func(**arguments)
                return result
            else:
                return f"Unknown function: {function_name}"
        except Exception as e:
            return f"Error executing {function_name}: {str(e)}"
    
    def run(self, message: str, max_iterations: int = 5) -> str:
        """Run the agent with function calling capability."""
        tracker = get_global_tracker()
        orchestrator_id = None
        
        # Start orchestrator tracking
        if tracker:
            orchestrator_id = tracker.start_orchestrator(message)
        
        messages = [
            {
                "role": "system",
                "content": "You are a helpful assistant that can get weather information, search a knowledge base, and work with specialist agents for data analysis and content creation. Use the available functions when needed to answer user questions."
            },
            {
                "role": "user", 
                "content": message
            }
        ]
        
        iteration = 0
        while iteration < max_iterations:
            try:
                # Make API call with function calling
                response = self.client.chat.completions.create(
                    model="gpt-3.5-turbo",
                    messages=messages,
                    functions=self.functions,
                    function_call="auto",
                    temperature=0
                )
                
                response_message = response.choices[0].message
                
                # Add assistant's response to messages
                messages.append({
                    "role": "assistant",
                    "content": response_message.content,
                    "function_call": response_message.function_call.__dict__ if response_message.function_call else None
                })
                
                # Check if the assistant wants to call a function
                if response_message.function_call:
                    function_name = response_message.function_call.name
                    function_args = json.loads(response_message.function_call.arguments)
                    
                    # Execute the function
                    function_result = self._execute_function(function_name, function_args)
                    
                    # Add function result to messages
                    messages.append({
                        "role": "function",
                        "name": function_name,
                        "content": function_result
                    })
                    
                    iteration += 1
                    continue
                else:
                    # No function call, return the response
                    final_response = response_message.content or "No response generated."
                    
                    # End orchestrator tracking
                    if tracker and orchestrator_id:
                        tracker.end_orchestrator(orchestrator_id, final_response)
                    
                    return final_response
                    
            except Exception as e:
                error_msg = f"Error processing request: {str(e)}"
                if tracker:
                    tracker.track_error(str(e), f"Orchestrator processing: {message}")
                    if orchestrator_id:
                        tracker.end_orchestrator(orchestrator_id, error_msg)
                return error_msg
        
        timeout_msg = "Maximum iterations reached. Please try a simpler query."
        if tracker and orchestrator_id:
            tracker.end_orchestrator(orchestrator_id, timeout_msg)
        return timeout_msg
    
    def stream_run(self, message: str):
        """Simple streaming simulation (not true streaming, but shows steps)."""
        print("🔄 Processing query...")
        result = self.run(message)
        yield {"final_response": result}


def create_direct_agent(openai_api_key: str = None) -> DirectWeatherRAGAgent:
    """Factory function to create a new direct agent instance."""
    return DirectWeatherRAGAgent(openai_api_key)


def create_tracked_agent(openai_api_key: str = None, session_name: str = None) -> tuple[DirectWeatherRAGAgent, AgentTracker]:
    """
    Factory function to create a tracked agent with integrated logging.
    
    Returns:
        tuple: (agent, tracker) - Use tracker.print_trace() to see full execution log
    """
    if not TRACKING_AVAILABLE:
        raise ImportError("Tracking system not available. Please check agent_tracker.py")
    
    # Create tracker
    tracker = AgentTracker(session_name)
    set_global_tracker(tracker)
    
    # Create agent
    agent = DirectWeatherRAGAgent(openai_api_key)
    
    return agent, tracker
