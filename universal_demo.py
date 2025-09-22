"""
Demonstration of Universal Agent Tracker - works with ANY agent pattern.
"""
import time
from typing import List, Dict, Any


# Example 1: Custom Agent Class
class CustomChatBot:
    def __init__(self, name: str):
        self.name = name
        self.conversation_history = []
    
    def chat(self, message: str) -> str:
        self.conversation_history.append(f"User: {message}")
        response = f"Bot {self.name}: I received '{message}'"
        self.conversation_history.append(response)
        time.sleep(0.1)  # Simulate processing
        return response
    
    def get_history(self) -> List[str]:
        return self.conversation_history
    
    def clear_history(self):
        self.conversation_history.clear()


# Example 2: Simple Function-based Agent
def simple_weather_agent(location: str) -> Dict[str, Any]:
    """Simple function-based agent."""
    time.sleep(0.2)  # Simulate API call
    return {
        "location": location,
        "temperature": "22°C",
        "condition": "Sunny",
        "timestamp": time.time()
    }


# Example 3: Complex Multi-method Agent
class DataAnalysisAgent:
    def __init__(self):
        self.data_cache = {}
    
    def load_data(self, source: str) -> bool:
        time.sleep(0.3)
        self.data_cache[source] = f"data_from_{source}"
        return True
    
    def analyze(self, data_key: str) -> Dict[str, Any]:
        time.sleep(0.5)
        return {
            "analysis": f"Analysis of {data_key}",
            "insights": ["insight1", "insight2"],
            "confidence": 0.85
        }
    
    def generate_report(self, analysis: Dict) -> str:
        time.sleep(0.2)
        return f"Report: {analysis.get('analysis', 'No analysis')}"


def demonstrate_universal_tracking():
    """Show how Universal Tracker works with ANY agent pattern."""
    print("🌟 Universal Agent Tracker Demonstration")
    print("=" * 60)
    print("Shows how ONE tracker can connect to ANY agent pattern!")
    print()
    
    from universal_tracker import UniversalAgentTracker, track_agent
    
    # Create universal tracker
    tracker = UniversalAgentTracker("universal_demo")
    
    print("🎯 SCENARIO 1: Custom Chat Bot")
    print("-" * 40)
    
    # Example 1: Wrap custom chat bot
    chatbot = CustomChatBot("Alice")
    tracked_chatbot = tracker.wrap_agent(chatbot, "chatbot_alice")
    
    # Use the tracked agent normally
    response1 = tracked_chatbot.chat("Hello!")
    response2 = tracked_chatbot.chat("How are you?")
    history = tracked_chatbot.get_history()
    
    print(f"✅ Chatbot responses tracked automatically!")
    print()
    
    print("🎯 SCENARIO 2: Function-based Agent")
    print("-" * 40)
    
    # Example 2: Wrap function
    tracked_weather = tracker.wrap_function(simple_weather_agent, "weather_func")
    
    # Use the tracked function
    weather_result = tracked_weather("Tokyo")
    
    print(f"✅ Function calls tracked automatically!")
    print()
    
    print("🎯 SCENARIO 3: Complex Multi-method Agent")  
    print("-" * 40)
    
    # Example 3: Wrap complex agent
    data_agent = DataAnalysisAgent()
    tracked_data_agent = tracker.wrap_agent(data_agent, "data_analyzer")
    
    # Use multiple methods
    tracked_data_agent.load_data("sales_db")
    analysis = tracked_data_agent.analyze("sales_db")
    report = tracked_data_agent.generate_report(analysis)
    
    print(f"✅ Complex agent with multiple methods tracked!")
    print()
    
    print("🎯 SCENARIO 4: Auto-discovery")
    print("-" * 40)
    
    # Example 4: Auto-wrap any object
    auto_wrapped = tracker.auto_discover_and_wrap(CustomChatBot("Bob"), "auto_bot")
    auto_response = auto_wrapped.chat("Auto-wrapped message!")
    
    print(f"✅ Auto-discovery wrapped all methods!")
    print()
    
    print("🎯 SCENARIO 5: Custom Events")
    print("-" * 40)
    
    # Example 5: Track custom events
    tracker.track_custom_event("user_login", {"user_id": 123, "timestamp": time.time()})
    tracker.track_llm_call("gpt-3.5-turbo", [{"role": "user", "content": "test"}], "response", 150.5)
    
    print(f"✅ Custom events and LLM calls tracked!")
    print()
    
    # Show complete trace
    print("🔍 COMPLETE UNIVERSAL TRACE:")
    print("=" * 60)
    tracker.print_universal_trace(show_data=True, max_data_length=100)
    
    # Export complete flow
    filename = tracker.export_flow()
    
    return tracker


def show_one_line_usage():
    """Demonstrate the one-line usage pattern."""
    print("\n🚀 ONE-LINE UNIVERSAL TRACKING")
    print("=" * 50)
    print("The goal: One instantiation, connects to any agent, pulls entire data flow")
    print()
    
    from universal_tracker import track_agent
    
    # ANY agent pattern - one line tracking!
    examples = [
        "tracked_agent, tracker = track_agent(your_custom_agent)",
        "tracked_agent, tracker = track_agent(langchain_agent)",  
        "tracked_agent, tracker = track_agent(openai_agent)",
        "tracked_agent, tracker = track_agent(any_agent_whatsoever)"
    ]
    
    for example in examples:
        print(f"✅ {example}")
    
    print("\n💡 Key Benefits:")
    benefits = [
        "🔗 Connects to ANY agent pattern automatically",
        "📊 Pulls complete data flow (inputs, outputs, timing)",
        "🎯 One instantiation works universally",
        "🔍 Auto-discovers methods and functions",
        "⚡ Zero code changes to existing agents",
        "📈 Tracks method calls, LLM requests, custom events",
        "💾 Exports complete flow analysis",
        "🎭 Works with classes, functions, any callable"
    ]
    
    for benefit in benefits:
        print(f"   {benefit}")


def compare_with_current():
    """Compare Universal Tracker with current AgentTracker."""
    print("\n📊 COMPARISON: Current vs Universal Tracker")
    print("=" * 60)
    
    comparison = [
        ("Flexibility", "Hardcoded patterns", "ANY agent pattern"),
        ("Setup", "Manual integration", "One-line wrapping"),
        ("Discovery", "Manual method tracking", "Auto-discovery"),
        ("Agent Types", "Specific to our agents", "Universal (any class/function)"),
        ("Integration", "Code changes required", "Zero code changes"),
        ("Event Types", "Fixed event types", "Universal + custom events"),
        ("Data Flow", "Partial coverage", "Complete flow capture"),
        ("Malleability", "Limited", "Fully malleable")
    ]
    
    print(f"{'Aspect':<15} {'Current':<25} {'Universal':<25}")
    print("-" * 65)
    
    for aspect, current, universal in comparison:
        print(f"{aspect:<15} {current:<25} {universal:<25}")
    
    print("\n🎯 Answer to your question:")
    print("✅ YES - Universal Tracker is truly malleable for ANY pattern")
    print("✅ YES - One instantiation connects to target agent") 
    print("✅ YES - Pulls entire data flow automatically")
    print("✅ BONUS - Works with multiple agents simultaneously")


if __name__ == "__main__":
    # Run the demonstration
    tracker = demonstrate_universal_tracking()
    
    # Show one-line usage
    show_one_line_usage()
    
    # Show comparison
    compare_with_current()
    
    print(f"\n🎉 Universal Agent Tracker Demo Complete!")
    print(f"📁 Check the exported JSON file for complete flow analysis.")
