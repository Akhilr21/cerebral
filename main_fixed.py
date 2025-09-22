"""
Main script to demonstrate the LangGraph agent with weather and RAG capabilities.
FIXED VERSION - No variable scope issues.
"""
import os
import sys
from dotenv import load_dotenv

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
    
    # Try to import tracking agent
    try:
        from direct_agent import create_tracked_agent
        has_tracking = True
        print("ℹ️  Using direct OpenAI agent with comprehensive tracking")
    except ImportError:
        try:
            from direct_agent import create_direct_agent
            has_tracking = False
            print("ℹ️  Using direct OpenAI agent (tracking unavailable)")
        except ImportError as e:
            print(f"❌ Failed to import agent: {e}")
            sys.exit(1)
    
    try:
        # Initialize agent and tracker
        if has_tracking:
            print("🤖 Initializing Multi-Agent System with Comprehensive Tracking...")
            try:
                agent, tracker = create_tracked_agent(session_name="main_demo")
                print("✅ Tracked agent system initialized successfully!")
                print("🔍 All interactions will be logged and displayed after each query.\n")
            except Exception as e:
                print(f"❌ Failed to initialize tracked agent: {e}")
                print("Falling back to regular agent...")
                agent = create_direct_agent()
                tracker = None
                has_tracking = False
        else:
            print("🤖 Initializing Agent without tracking...")
            agent = create_direct_agent()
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
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()

