"""
Test script for the multi-agent system with specialist agents.
"""
import os
import sys
from dotenv import load_dotenv

def test_specialist_functions():
    """Test the specialist functions directly."""
    print("🧪 Testing Specialist Functions Directly...\n")
    
    from functions import (
        analyze_data_with_specialist,
        generate_business_insights, 
        create_content_with_specialist,
        summarize_with_specialist
    )
    
    # Test without API key first (should show graceful error handling)
    print("1. Testing Data Analysis (without API key):")
    print("-" * 50)
    result = analyze_data_with_specialist("What are the trends in our sales data?")
    print(result[:200] + "..." if len(result) > 200 else result)
    print()
    
    print("2. Testing Business Insights (without API key):")
    print("-" * 50)
    result = generate_business_insights("customer satisfaction", "NPS score, retention rate")
    print(result[:200] + "..." if len(result) > 200 else result)
    print()
    
    print("3. Testing Content Creation (without API key):")
    print("-" * 50)
    result = create_content_with_specialist("Write about AI benefits", "professional", "short")
    print(result[:200] + "..." if len(result) > 200 else result)
    print()

def test_multi_agent_system():
    """Test the complete multi-agent system."""
    load_dotenv()
    
    openai_api_key = os.getenv("OPENAI_API_KEY")
    if not openai_api_key or openai_api_key == "your_openai_api_key_here":
        print("⚠️  OpenAI API key not found - testing with mock responses only")
        test_specialist_functions()
        return
    
    print("🤖 Testing Multi-Agent System with Real API...\n")
    
    try:
        from direct_agent import create_direct_agent
        agent = create_direct_agent()
        
        # Test queries that use specialist agents
        test_queries = [
            {
                "query": "Analyze customer satisfaction trends",
                "description": "Should call Data Analyst specialist"
            },
            {
                "query": "Write a short professional summary about machine learning benefits",
                "description": "Should call Creative Writer specialist"
            },
            {
                "query": "Get weather in Tokyo and analyze the data patterns",
                "description": "Should call weather function and Data Analyst specialist"
            },
            {
                "query": "Search for AI information and create engaging content about it",
                "description": "Should call RAG search and Creative Writer specialist"
            }
        ]
        
        for i, test in enumerate(test_queries, 1):
            print(f"{'='*70}")
            print(f"Test {i}: {test['query']}")
            print(f"Expected: {test['description']}")
            print(f"{'='*70}")
            
            try:
                response = agent.run(test['query'])
                print(f"🤖 Response:\n{response}\n")
            except Exception as e:
                print(f"❌ Error: {e}\n")
        
        print("✅ Multi-agent system test completed!")
        
    except Exception as e:
        print(f"❌ Failed to test multi-agent system: {e}")

def show_agent_capabilities():
    """Show the capabilities of the multi-agent system."""
    print("🎯 Multi-Agent System Capabilities")
    print("=" * 50)
    
    capabilities = [
        {
            "category": "Weather & Information",
            "functions": [
                "get_weather - Get current weather for any location",
                "search_knowledge_base - Search mock knowledge database"
            ]
        },
        {
            "category": "Data Analysis Specialist",
            "functions": [
                "analyze_data_with_specialist - Comprehensive data analysis with insights",
                "generate_business_insights - Strategic business recommendations"
            ],
            "system_prompt": "Senior Data Analyst with statistical expertise"
        },
        {
            "category": "Creative Writing Specialist", 
            "functions": [
                "create_content_with_specialist - Generate engaging content",
                "summarize_with_specialist - Create compelling summaries"
            ],
            "system_prompt": "Creative Writing AI with storytelling expertise"
        }
    ]
    
    for cap in capabilities:
        print(f"\n📋 {cap['category']}")
        print("-" * 30)
        for func in cap['functions']:
            print(f"  • {func}")
        if 'system_prompt' in cap:
            print(f"  🎭 System Prompt: {cap['system_prompt']}")
    
    print(f"\n💡 Example Multi-Agent Queries:")
    examples = [
        "Analyze sales data and create a professional report about the findings",
        "Get weather in Paris, search for travel tips, and write engaging content about visiting Paris",
        "Generate business insights for our product launch and summarize the key points",
        "Search for AI trends and analyze the market opportunities"
    ]
    
    for i, example in enumerate(examples, 1):
        print(f"  {i}. {example}")

def main():
    """Run all multi-agent tests."""
    print("🚀 Multi-Agent System Test Suite")
    print("=" * 50)
    
    # Show capabilities first
    show_agent_capabilities()
    print("\n")
    
    # Run tests
    test_multi_agent_system()

if __name__ == "__main__":
    main()
