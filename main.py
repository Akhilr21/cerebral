"""
Main script to demonstrate the LangGraph agent with weather and RAG capabilities.
"""
import os
import sys
from dotenv import load_dotenv

# Try different agent implementations in order of preference
agent_type = "unknown"
tracking_available = False

try:
    from direct_agent import create_tracked_agent, create_direct_agent
    agent_type = "direct OpenAI with tracking"
    tracking_available = True
    print("ℹ️  Using direct OpenAI agent with comprehensive tracking")
except ImportError:
    try:
        from direct_agent import create_direct_agent as create_agent
        agent_type = "direct OpenAI"
        print("ℹ️  Using direct OpenAI agent (tracking unavailable)")
    except ImportError:
        try:
            from simple_agent import create_simple_agent as create_agent
            agent_type = "simplified LangChain"
            print("ℹ️  Using simplified LangChain agent")
        except ImportError:
            try:
                from agent import create_agent
                agent_type = "original LangChain"
                print("ℹ️  Using original LangChain agent")
            except ImportError as e:
                print(f"❌ Failed to import any agent: {e}")
                sys.exit(1)

def main():
    """Main function to run the agent demo."""
    # Load environment variables
    load_dotenv()
    
    # Check for OpenAI API key
    openai_api_key = os.getenv("OPENAI_API_KEY")
    if not openai_api_key or openai_api_key == "your_openai_api_key_here":
        print("❌ Error: OpenAI API key not found!")
        print("Please set your OPENAI_API_KEY in a .env file or environment variable.")
        print("You can copy env_example.txt to .env and add your API key.")
        sys.exit(1)
    
    try:
        agent = None
        tracker = None
        
        if tracking_available:
            print("🤖 Initializing Multi-Agent System with Comprehensive Tracking...")
            
            try:
                # Create tracked agent
                agent, tracker = create_tracked_agent(session_name="main_demo")
                print("✅ Tracked agent system initialized successfully!")
                print("🔍 All interactions will be logged and displayed after each query.\n")
            except Exception as e:
                print(f"❌ Failed to initialize tracked agent: {e}")
                print("Falling back to regular agent...")
                tracking_available = False
        
        if not tracking_available:
            print("🤖 Initializing Agent without tracking...")
            # Create regular agent
            if 'create_direct_agent' in globals():
                agent = create_direct_agent()
            else:
                agent = create_agent()
            tracker = None
            print("✅ Agent initialized successfully!\n")
        
        # Demo queries including specialist agents
        demo_queries = [
            "What's the weather like in San Francisco?",
            "Search for information about machine learning",
            "Can you analyze sales performance data for Q3 2024?",
            "Generate business insights for e-commerce customer retention with metrics: conversion rate, churn rate, customer lifetime value",
            "Write a professional blog post about the benefits of AI in healthcare",
            "Can you get the weather in London, search for Python programming tips, and create a summary of the search results?",
            "Analyze user engagement trends and create content about improving user experience"
        ]
        
        print("🎯 Running demo queries...\n")
        
        for i, query in enumerate(demo_queries, 1):
            print(f"{'='*80}")
            print(f"Demo Query {i}: {query}")
            print(f"{'='*80}")
            
            try:
                response = agent.run(query)
                print(f"🤖 Final Response:\n{response}\n")
                
                # Show tracking logs if available
                if tracker:
                    print("🔍 EXECUTION TRACE:")
                    print("-" * 60)
                    tracker.print_trace(show_responses=True, max_response_length=150)
                    
                    # Clear events for next query to keep logs clean
                    if i < len(demo_queries):
                        print(f"📝 Clearing trace for next query...\n")
                        tracker.events.clear()
                        
            except Exception as e:
                print(f"❌ Error processing query: {e}")
                if tracker and tracker.events:
                    print("🔍 Error trace:")
                    tracker.print_trace(show_responses=False)
                print()
        
        # Interactive mode
        print(f"{'='*60}")
        print("🎮 Interactive Mode - Type 'quit' to exit")
        print(f"{'='*60}")
        
        while True:
            try:
                user_input = input("\n👤 You: ").strip()
                
                if user_input.lower() in ['quit', 'exit', 'q']:
                    print("👋 Goodbye!")
                    break
                
                if not user_input:
                    continue
                
                response = agent.run(user_input)
                print(f"🤖 Response: {response}")
                
                # Show tracking logs if available
                if tracker:
                    print("\n🔍 Execution Trace:")
                    tracker.print_trace(show_responses=False, max_response_length=100)
                    # Clear for next interaction
                    tracker.events.clear()
                
            except KeyboardInterrupt:
                print("\n👋 Goodbye!")
                break
            except Exception as e:
                print(f"❌ Error: {e}")
        
        # Export final session if tracking was used
        if tracker:
            print(f"\n💾 Exporting complete session trace...")
            filename = tracker.export_to_json()
            print(f"📄 Complete session saved to: {filename}")
    
    except Exception as e:
        print(f"❌ Failed to initialize agent: {e}")
        sys.exit(1)


def demo_streaming():
    """Demonstrate streaming capabilities of the agent."""
    load_dotenv()
    
    openai_api_key = os.getenv("OPENAI_API_KEY")
    if not openai_api_key or openai_api_key == "your_openai_api_key_here":
        print("❌ Error: OpenAI API key not found!")
        return
    
    print("🎬 Streaming Demo")
    print("="*50)
    
    try:
        agent = create_agent()
        query = "What's the weather in Tokyo and search for information about artificial intelligence?"
        
        print(f"Query: {query}\n")
        print("Streaming response:")
        
        # Check if the agent has stream_run method
        if hasattr(agent, 'stream_run'):
            for output in agent.stream_run(query):
                for key, value in output.items():
                    print(f"Step: {key}")
                    if 'messages' in value:
                        for msg in value['messages']:
                            if hasattr(msg, 'content') and msg.content:
                                print(f"  Content: {msg.content}")
                            if hasattr(msg, 'tool_calls') and msg.tool_calls:
                                for tool_call in msg.tool_calls:
                                    print(f"  Tool Call: {tool_call['name']} with args: {tool_call['args']}")
                print("-" * 30)
        else:
            # Fall back to regular run if streaming not available
            print("Streaming not available, using regular response:")
            response = agent.run(query)
            print(response)
            
    except Exception as e:
        print(f"❌ Streaming demo failed: {e}")
        print("Try running the regular demo instead.")


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--stream":
        demo_streaming()
    else:
        main()
