"""
Demo script for the comprehensive tracking system.
Shows how to track every tool call, system prompt, and response across all agents.
"""
import os
from dotenv import load_dotenv

def main():
    """Demonstrate the tracking system with complex multi-agent queries."""
    load_dotenv()
    
    # Check API key
    if not os.getenv("OPENAI_API_KEY") or os.getenv("OPENAI_API_KEY") == "your_openai_api_key_here":
        print("❌ Please set your OPENAI_API_KEY in .env file first!")
        print("This demo requires a real API key to show agent interactions.")
        return
    
    try:
        from direct_agent import create_tracked_agent
        
        print("🔍 Multi-Agent Tracking System Demo")
        print("=" * 60)
        print("This demo shows complete tracking of:")
        print("• Orchestrator start/end")
        print("• Function calls and responses") 
        print("• Agent creation with system prompts")
        print("• Agent interactions (prompts + responses)")
        print("• Error handling")
        print("• Complete execution trace")
        print("=" * 60)
        
        # Test queries that demonstrate different tracking scenarios
        test_scenarios = [
            {
                "name": "Simple Weather Query",
                "query": "What's the weather in Tokyo?",
                "description": "Tests basic function call tracking"
            },
            {
                "name": "Data Analysis with Specialist",
                "query": "Analyze customer satisfaction trends for our e-commerce platform",
                "description": "Tests specialist agent creation and interaction tracking"
            },
            {
                "name": "Complex Multi-Agent Query",
                "query": "Get weather in London, analyze seasonal business patterns, and create a professional summary of the insights",
                "description": "Tests multiple function calls and agent interactions"
            }
        ]
        
        for i, scenario in enumerate(test_scenarios, 1):
            print(f"\n🎯 SCENARIO {i}: {scenario['name']}")
            print(f"Description: {scenario['description']}")
            print(f"Query: {scenario['query']}")
            print("-" * 60)
            
            # Create tracked agent for this scenario
            agent, tracker = create_tracked_agent(session_name=f"scenario_{i}")
            
            try:
                # Run the query
                print("🚀 Executing query...")
                response = agent.run(scenario['query'])
                
                print(f"\n✅ Final Response:")
                print(f"{response[:300]}{'...' if len(response) > 300 else ''}")
                
                # Show the complete trace
                print(f"\n📋 COMPLETE EXECUTION TRACE:")
                tracker.print_trace(show_responses=True, max_response_length=150)
                
                # Show session summary
                summary = tracker.get_session_summary()
                print(f"📊 Quick Summary:")
                print(f"   • {summary['total_events']} total events")
                print(f"   • {len(summary['agents_used'])} agents used: {', '.join(summary['agents_used']) if summary['agents_used'] else 'None'}")
                print(f"   • {len(summary['functions_called'])} functions called: {', '.join(summary['functions_called']) if summary['functions_called'] else 'None'}")
                print(f"   • Total execution time: {summary['total_duration_ms']:.1f}ms")
                
                # Export trace
                filename = tracker.export_to_json()
                print(f"💾 Trace exported to: {filename}")
                
            except Exception as e:
                print(f"❌ Error in scenario: {e}")
                # Even with errors, show what was tracked
                if tracker.events:
                    tracker.print_trace()
            
            print("\n" + "=" * 80 + "\n")
        
        print("🎉 Tracking Demo Complete!")
        print("\nKey Features Demonstrated:")
        print("✅ Orchestrator lifecycle tracking")
        print("✅ Function call and response tracking") 
        print("✅ Specialist agent creation tracking")
        print("✅ System prompt capture")
        print("✅ Agent interaction timing")
        print("✅ Error tracking and handling")
        print("✅ Complete execution visualization")
        print("✅ JSON export capability")
        
    except ImportError as e:
        print(f"❌ Import error: {e}")
        print("Make sure all tracking components are properly installed.")
    except Exception as e:
        print(f"❌ Demo failed: {e}")


def simple_tracking_example():
    """Show the simplest way to use tracking - single line instantiation."""
    print("🔍 Simple Tracking Example - Single Line Usage")
    print("=" * 50)
    
    try:
        from direct_agent import create_tracked_agent
        
        # Single line instantiation with tracking!
        agent, tracker = create_tracked_agent(session_name="simple_example")
        
        print("✅ Tracker created and integrated in one line!")
        print("Now every agent interaction will be automatically tracked.\n")
        
        # Run a simple query
        response = agent.run("What's the weather in Paris and search for travel tips?")
        
        # View the complete trace
        tracker.print_trace()
        
        print("🎯 That's it! Complete multi-agent tracking in just one line of setup.")
        
    except Exception as e:
        print(f"❌ Error: {e}")


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == "--simple":
        simple_tracking_example()
    else:
        main()
