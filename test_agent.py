"""
Simple test script to verify the agent works with mock data.
This can be run without API keys for basic functionality testing.
"""
import os
import sys
from functions import get_weather, search_knowledge_base

def test_functions():
    """Test the individual functions without the agent."""
    print("🧪 Testing individual functions...\n")
    
    # Test weather function
    print("1. Testing Weather Function:")
    print("-" * 30)
    weather_result = get_weather("Paris")
    print(weather_result)
    print()
    
    # Test RAG function
    print("2. Testing RAG Search Function:")
    print("-" * 30)
    rag_result = search_knowledge_base("machine learning algorithms", top_k=2)
    print(rag_result)
    print()

def test_agent_mock():
    """Test the agent with a mock OpenAI key (will fail gracefully)."""
    print("🤖 Testing Agent (Mock Mode)...")
    print("-" * 40)
    
    # Set a fake API key to test initialization
    os.environ["OPENAI_API_KEY"] = "sk-fake-key-for-testing"
    
    try:
        from agent import create_agent
        agent = create_agent()
        print("✅ Agent initialized successfully (with mock API key)")
        print("ℹ️  Note: Actual queries will fail without a real OpenAI API key")
    except Exception as e:
        print(f"❌ Agent initialization failed: {e}")

def main():
    """Run all tests."""
    print("🚀 LangGraph Weather & RAG Agent - Test Suite")
    print("=" * 50)
    
    # Test functions first (these work without API keys)
    test_functions()
    
    # Test agent initialization
    test_agent_mock()
    
    print("\n✅ Basic functionality tests completed!")
    print("\nTo run the full agent with real queries:")
    print("1. Set your OPENAI_API_KEY in a .env file")
    print("2. Run: python main.py")

if __name__ == "__main__":
    main()
