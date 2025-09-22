"""
Quick test script for each functionality.
Run this after setting your OPENAI_API_KEY.
"""
import os
from dotenv import load_dotenv

def main():
    load_dotenv()
    
    # Check API key
    if not os.getenv("OPENAI_API_KEY") or os.getenv("OPENAI_API_KEY") == "your_openai_api_key_here":
        print("❌ Please set your OPENAI_API_KEY in .env file first!")
        return
    
    from direct_agent import create_direct_agent
    
    agent = create_direct_agent()
    
    test_queries = [
        {
            "name": "Weather Function",
            "query": "What's the weather like in Tokyo?",
            "function": "get_weather"
        },
        {
            "name": "RAG Search",
            "query": "Search for information about machine learning algorithms",
            "function": "search_knowledge_base"
        },
        {
            "name": "Data Analysis",
            "query": "Analyze customer satisfaction trends for our e-commerce platform",
            "function": "analyze_data_with_specialist"
        },
        {
            "name": "Business Insights",
            "query": "Generate business insights for mobile app user engagement with metrics: DAU, retention rate, session length",
            "function": "generate_business_insights"
        },
        {
            "name": "Content Creation",
            "query": "Write a professional blog post about the benefits of remote work",
            "function": "create_content_with_specialist"
        },
        {
            "name": "Content Summarization",
            "query": "Create an executive summary of this content: 'Artificial intelligence is transforming industries by automating processes, improving decision-making, and enabling new capabilities. Companies are investing heavily in AI technologies to stay competitive. However, challenges include data privacy, ethical considerations, and the need for skilled professionals.'",
            "function": "summarize_with_specialist"
        }
    ]
    
    print("🚀 Testing Each Functionality\n")
    
    for i, test in enumerate(test_queries, 1):
        print(f"{'='*60}")
        print(f"Test {i}: {test['name']}")
        print(f"Expected Function: {test['function']}")
        print(f"{'='*60}")
        print(f"Query: {test['query']}")
        print(f"{'='*60}")
        
        try:
            response = agent.run(test['query'])
            print(f"✅ Response:\n{response[:500]}{'...' if len(response) > 500 else ''}\n")
        except Exception as e:
            print(f"❌ Error: {e}\n")
    
    # Multi-function test
    print(f"{'='*60}")
    print("Multi-Function Test")
    print(f"{'='*60}")
    multi_query = "Get the weather in London, search for travel information, and create a creative summary of the travel tips"
    print(f"Query: {multi_query}")
    print(f"{'='*60}")
    
    try:
        response = agent.run(multi_query)
        print(f"✅ Multi-Function Response:\n{response[:500]}{'...' if len(response) > 500 else ''}")
    except Exception as e:
        print(f"❌ Multi-Function Error: {e}")

if __name__ == "__main__":
    main()
