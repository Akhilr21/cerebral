# Multi-Agent System with Comprehensive Tracking

This project implements a sophisticated multi-agent system with comprehensive tracking capabilities. It includes weather data retrieval, knowledge base search, specialist agents for data analysis and content creation, and advanced tracking systems to monitor all agent interactions.

## 🚀 Quick Start

1. **Install Dependencies**
```bash
pip install -r requirements.txt
```

2. **Set Up Environment Variables**
   ```bash
   cp env_example.txt .env
   # Edit .env and add your API keys
   ```

3. **Run the Main Demo**
   ```bash
   python main.py
   ```

## 📁 Project Structure & File Descriptions

### 🔧 Core Agent Files (Currently Relevant)

#### `main.py` - Main Entry Point ⭐
**Status: ACTIVE - Primary entry point**
- Automatically detects and loads the best available agent implementation
- Supports both tracked and untracked agent execution
- Includes demo queries and interactive mode
- Handles fallbacks if tracking is unavailable
- **Usage**: `python main.py` or `python main.py --stream`

#### `direct_agent.py` - Primary Agent Implementation ⭐
**Status: ACTIVE - Recommended agent**
- Direct OpenAI API integration without LangChain dependencies
- Includes comprehensive function calling capabilities
- Integrates with tracking system when available
- Supports weather, knowledge base search, and specialist agents
- **Key Functions**: `create_direct_agent()`, `create_tracked_agent()`

#### `agent_tracker.py` - Comprehensive Tracking System ⭐
**Status: ACTIVE - Core tracking functionality**
- Tracks every tool call, system prompt, and response across all agents
- Provides detailed execution traces with timing information
- Supports hierarchical tracking of nested function calls
- Exports tracking data to JSON for analysis
- **Key Classes**: `AgentTracker`, `TrackingEvent`, `EventType`

#### `universal_tracker.py` - Universal Agent Wrapper ⭐
**Status: ACTIVE - Advanced tracking**
- Malleable tracker that can wrap ANY agent pattern
- Automatically discovers and tracks all agent methods
- Provides universal event tracking for complex systems
- Supports auto-wrapping of functions and objects
- **Key Classes**: `UniversalAgentTracker`, `UniversalEvent`

#### `functions.py` - Function Tools ⭐
**Status: ACTIVE - Core functionality**
- Weather data retrieval (real API + mock fallback)
- Knowledge base search simulation
- Integration with specialist agents
- Tracking decorators for all functions
- **Key Functions**: `get_weather()`, `search_knowledge_base()`, specialist functions

#### `specialist_agent.py` - Specialist Agents ⭐
**Status: ACTIVE - Enhanced capabilities**
- Data Analyst Agent for statistical analysis and insights
- Creative Writer Agent for content generation and summarization
- Each agent has specialized system prompts and capabilities
- Integrates with main agent through function calls
- **Key Classes**: `DataAnalystAgent`, `CreativeWriterAgent`

### 🔄 Alternative Agent Implementations

#### `simple_agent.py` - Simplified LangChain Agent
**Status: FALLBACK - Used when direct_agent unavailable**
- Simplified version using LangChain
- Basic weather and search functionality
- Less feature-rich than direct_agent

#### `agent.py` - Original LangChain Agent
**Status: FALLBACK - Legacy implementation**
- Original LangChain-based implementation
- May have compatibility issues with newer dependencies
- Kept for backward compatibility

### 🧪 Testing & Demo Files

#### `test_main_tracking.py` - Tracking System Tests
**Status: TESTING - Validates tracking functionality**
- Tests the comprehensive tracking system
- Validates event recording and trace generation
- Useful for debugging tracking issues

#### `universal_demo.py` - Universal Tracker Demo
**Status: DEMO - Shows universal tracking capabilities**
- Demonstrates universal tracker wrapping any agent
- Shows auto-discovery and method wrapping
- Example of advanced tracking features

#### `tracking_demo.py` - Basic Tracking Demo
**Status: DEMO - Basic tracking examples**
- Simple examples of tracking functionality
- Good starting point for understanding tracking

#### Test Files (`test_*.py`, `quick_test.py`)
**Status: TESTING - Various test scenarios**
- Multiple test files for different components
- Quick tests for basic functionality validation

### 📋 Configuration & Documentation

#### `requirements.txt` - Dependencies ⭐
**Status: ACTIVE - Required dependencies**
```
langgraph==0.2.39
langchain==0.3.7
langchain-openai==0.2.8
langchain-core==0.3.7
openai==1.51.2
requests==2.32.3
python-dotenv==1.0.1
pydantic==2.9.2
```

#### `env_example.txt` - Environment Template ⭐
**Status: ACTIVE - Configuration template**
```
OPENAI_API_KEY=your_openai_api_key_here
WEATHER_API_KEY=your_openweathermap_api_key_here
```

### 🗑️ Legacy/Fixed Files

#### `main_fixed.py` - Fixed Version of Main
**Status: ARCHIVE - Superseded by main.py**
- Previous version with fixes
- Functionality merged into main.py

## 🎯 Current Recommended Setup

### For Basic Usage:
```python
from main import main
main()  # Runs with best available agent + tracking
```

### For Advanced Tracking:
```python
from direct_agent import create_tracked_agent
from universal_tracker import track_agent

# Option 1: Use built-in tracking
agent, tracker = create_tracked_agent(session_name="my_session")
response = agent.run("What's the weather in Tokyo?")
tracker.print_trace()

# Option 2: Use universal tracker
from direct_agent import create_direct_agent
agent = create_direct_agent()
tracked_agent, universal_tracker = track_agent(agent, "universal_session")
response = tracked_agent.run("Search for machine learning info")
universal_tracker.print_universal_trace()
```

### For Custom Function Tracking:
```python
from universal_tracker import UniversalAgentTracker

tracker = UniversalAgentTracker("custom_session")

# Wrap any function
@tracker.wrap_function
def my_custom_function(data):
    return process_data(data)

# Track custom events
tracker.track_custom_event("user_action", {"action": "click", "button": "submit"})
```

## 🔧 Setup Instructions

### 1. Environment Setup
```bash
# Clone or download the project
cd strandsagent_gainsight

# Install Python dependencies
pip install -r requirements.txt

# Set up environment variables
cp env_example.txt .env
```

### 2. Configure API Keys
Edit `.env` file:
```bash
# Required for all functionality
OPENAI_API_KEY=sk-your-actual-openai-key-here

# Optional - for real weather data (will use mock data if not provided)
WEATHER_API_KEY=your-openweathermap-api-key-here
```

### 3. Test the Setup
```bash
# Run basic test
python quick_test.py

# Run full demo with tracking
python main.py

# Test universal tracking
python universal_demo.py
```

## 🎮 Usage Examples

### Basic Agent Usage
```bash
python main.py
```
This will:
- Auto-detect the best available agent
- Run demo queries showing weather, search, and specialist capabilities
- Display comprehensive tracking information
- Enter interactive mode for custom queries

### Streaming Demo
```bash
python main.py --stream
```

### Custom Integration
```python
from direct_agent import create_tracked_agent

# Create tracked agent
agent, tracker = create_tracked_agent(session_name="my_app")

# Use the agent
response = agent.run("Analyze sales performance for Q3 and create a summary")

# View execution trace
tracker.print_trace(show_responses=True)

# Export trace to JSON
tracker.export_to_json("my_session_trace.json")
```

## 🔍 Tracking System Features

### AgentTracker (agent_tracker.py)
- **Function Call Tracking**: Every tool call with arguments and responses
- **Agent Interaction Tracking**: System prompts, user inputs, and responses
- **Hierarchical Tracking**: Parent-child relationships between events
- **Performance Metrics**: Execution times for all operations
- **Error Tracking**: Comprehensive error logging with context
- **Export Capabilities**: JSON export for analysis and debugging

### UniversalTracker (universal_tracker.py)
- **Universal Wrapping**: Can wrap ANY Python object or agent
- **Auto-Discovery**: Automatically finds and wraps all callable methods
- **Method-Level Tracking**: Tracks individual method calls within agents
- **Custom Event Tracking**: Support for application-specific events
- **LLM Call Tracking**: Specialized tracking for language model interactions
- **Flow Analysis**: Comprehensive analysis of data flow patterns

## 🛠️ Troubleshooting

### Common Issues:

1. **"OpenAI API key not found"**
   - Ensure `.env` file exists with valid `OPENAI_API_KEY`
   - Check that the key starts with `sk-`

2. **"Tracking system not available"**
   - Check that `agent_tracker.py` is in the same directory
   - Verify no import errors in the tracking modules

3. **"Specialist agents not available"**
   - Check that `specialist_agent.py` is accessible
   - Verify OpenAI API key is set correctly

4. **Mock weather data appearing**
   - This is normal if `WEATHER_API_KEY` is not set
   - Add OpenWeatherMap API key to `.env` for real weather data

### Debug Mode:
```python
from direct_agent import create_tracked_agent

agent, tracker = create_tracked_agent(session_name="debug")
try:
    response = agent.run("your query here")
except Exception as e:
    print("Error occurred:")
    tracker.print_trace(show_responses=False)
```

## 📊 Monitoring & Analysis

The tracking system generates detailed JSON logs that can be analyzed for:
- **Performance Optimization**: Identify slow function calls
- **Error Analysis**: Track error patterns and contexts
- **Usage Patterns**: Understand how agents are being used
- **System Debugging**: Trace execution flow for troubleshooting

Export files are saved with timestamps and can be imported into analysis tools or databases for further processing.

## 🎯 Next Steps

1. **Start with `main.py`** - Run the demo to see all capabilities
2. **Explore tracking output** - Understand the comprehensive logging
3. **Try custom queries** - Use interactive mode to test specific scenarios
4. **Review exported JSON** - Analyze the detailed execution traces
5. **Integrate into your application** - Use the tracking system in your own projects

The system is designed to be both powerful and easy to use, with automatic fallbacks and comprehensive error handling to ensure reliable operation.