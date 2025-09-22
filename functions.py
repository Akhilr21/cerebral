"""
Function tools for the LangGraph agent.
"""
import json
import random
from datetime import datetime, timedelta
from typing import Dict, List, Any
import requests
import os

# Import specialist agents
try:
    from specialist_agent import create_data_analyst, create_creative_writer
    SPECIALISTS_AVAILABLE = True
except ImportError:
    SPECIALISTS_AVAILABLE = False

# Import tracking system
try:
    from agent_tracker import get_global_tracker, track_if_enabled
    TRACKING_AVAILABLE = True
except ImportError:
    TRACKING_AVAILABLE = False
    get_global_tracker = lambda: None
    track_if_enabled = lambda f: f


@track_if_enabled
def get_weather(location: str = "New York") -> str:
    """
    Get the most recent weather information for a given location.
    
    Args:
        location (str): The location to get weather for. Defaults to "New York".
        
    Returns:
        str: JSON string containing weather information.
    """
    # Check if we have a real API key
    api_key = os.getenv("WEATHER_API_KEY")
    
    if api_key and api_key != "your_openweathermap_api_key_here":
        # Make real API call to OpenWeatherMap
        try:
            url = f"http://api.openweathermap.org/data/2.5/weather"
            params = {
                "q": location,
                "appid": api_key,
                "units": "imperial"
            }
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()
            
            weather_info = {
                "location": data["name"],
                "country": data["sys"]["country"],
                "temperature": f"{data['main']['temp']}°F",
                "feels_like": f"{data['main']['feels_like']}°F",
                "description": data["weather"][0]["description"].title(),
                "humidity": f"{data['main']['humidity']}%",
                "wind_speed": f"{data['wind']['speed']} mph",
                "timestamp": datetime.now().isoformat()
            }
            return json.dumps(weather_info, indent=2)
            
        except Exception as e:
            # Fall back to mock data if API fails
            pass
    
    # Mock weather data when no API key or API fails
    mock_conditions = [
        "Sunny", "Partly Cloudy", "Cloudy", "Light Rain", "Heavy Rain", 
        "Snow", "Foggy", "Windy", "Thunderstorms"
    ]
    
    weather_info = {
        "location": location,
        "country": "US",
        "temperature": f"{random.randint(20, 85)}°F",
        "feels_like": f"{random.randint(18, 88)}°F",
        "description": random.choice(mock_conditions),
        "humidity": f"{random.randint(30, 90)}%",
        "wind_speed": f"{random.randint(0, 25)} mph",
        "timestamp": datetime.now().isoformat(),
        "note": "This is mock weather data. Set WEATHER_API_KEY for real data."
    }
    
    return json.dumps(weather_info, indent=2)


@track_if_enabled
def search_knowledge_base(query: str, top_k: int = 3) -> str:
    """
    Mock RAG database search that simulates semantic search.
    
    Args:
        query (str): The search query.
        top_k (int): Number of top results to return. Defaults to 3.
        
    Returns:
        str: JSON string containing mock search results.
    """
    # Mock knowledge base with various topics
    mock_documents = [
        {
            "id": "doc_001",
            "title": "Introduction to Machine Learning",
            "content": "Machine learning is a subset of artificial intelligence that focuses on algorithms that can learn and make decisions from data without being explicitly programmed.",
            "category": "AI/ML",
            "score": 0.95
        },
        {
            "id": "doc_002", 
            "title": "Python Programming Best Practices",
            "content": "Writing clean, readable Python code involves following PEP 8 guidelines, using meaningful variable names, and implementing proper error handling.",
            "category": "Programming",
            "score": 0.89
        },
        {
            "id": "doc_003",
            "title": "Weather Prediction Models",
            "content": "Modern weather forecasting relies on complex numerical models that process atmospheric data to predict future weather conditions.",
            "category": "Science",
            "score": 0.87
        },
        {
            "id": "doc_004",
            "title": "Database Design Principles",
            "content": "Effective database design involves normalization, proper indexing, and understanding relationships between different data entities.",
            "category": "Database",
            "score": 0.82
        },
        {
            "id": "doc_005",
            "title": "Natural Language Processing",
            "content": "NLP combines computational linguistics with machine learning to help computers understand, interpret and generate human language.",
            "category": "AI/ML",
            "score": 0.91
        },
        {
            "id": "doc_006",
            "title": "Web Development Frameworks",
            "content": "Modern web frameworks like React, Vue, and Angular provide powerful tools for building interactive user interfaces and web applications.",
            "category": "Web Development",
            "score": 0.78
        },
        {
            "id": "doc_007",
            "title": "Climate Change Research",
            "content": "Scientific research shows that global temperatures are rising due to increased greenhouse gas emissions from human activities.",
            "category": "Science",
            "score": 0.85
        },
        {
            "id": "doc_008",
            "title": "Cybersecurity Fundamentals",
            "content": "Protecting digital systems requires understanding common threats, implementing strong authentication, and maintaining regular security updates.",
            "category": "Security",
            "score": 0.80
        }
    ]
    
    # Simple mock semantic search - filter by keywords and randomize scores
    query_lower = query.lower()
    relevant_docs = []
    
    for doc in mock_documents:
        # Simple relevance scoring based on keyword matching
        content_lower = doc["content"].lower()
        title_lower = doc["title"].lower()
        
        score = 0
        query_words = query_lower.split()
        
        for word in query_words:
            if word in title_lower:
                score += 0.3
            if word in content_lower:
                score += 0.2
                
        # Add some randomness to simulate semantic similarity
        score += random.uniform(0, 0.4)
        
        if score > 0.1:  # Only include somewhat relevant results
            doc_copy = doc.copy()
            doc_copy["relevance_score"] = round(score, 3)
            relevant_docs.append(doc_copy)
    
    # Sort by relevance score and take top_k
    relevant_docs.sort(key=lambda x: x["relevance_score"], reverse=True)
    top_results = relevant_docs[:top_k]
    
    # If no relevant docs found, return a few random ones
    if not top_results:
        top_results = random.sample(mock_documents, min(top_k, len(mock_documents)))
        for doc in top_results:
            doc["relevance_score"] = round(random.uniform(0.1, 0.5), 3)
    
    search_results = {
        "query": query,
        "total_results": len(relevant_docs),
        "returned_results": len(top_results),
        "results": top_results,
        "timestamp": datetime.now().isoformat(),
        "note": "This is a mock RAG database search simulation."
    }
    
    return json.dumps(search_results, indent=2)


def analyze_data_with_specialist(query: str, data_context: str = None) -> str:
    """
    Call the Data Analyst specialist agent to perform data analysis.
    
    Args:
        query (str): The analysis question or request
        data_context (str): Optional context about the data
        
    Returns:
        str: Analysis results and recommendations from the specialist agent
    """
    if not SPECIALISTS_AVAILABLE:
        return json.dumps({
            "error": "Specialist agents not available",
            "message": "Data analysis specialist could not be loaded",
            "timestamp": datetime.now().isoformat()
        }, indent=2)
    
    try:
        # Create the specialist agent
        analyst = create_data_analyst()
        
        # Perform the analysis
        result = analyst.analyze_data(query, data_context)
        
        # Wrap in a structured response
        response = {
            "specialist": "Data Analyst Agent",
            "query": query,
            "data_context": data_context,
            "analysis": result,
            "timestamp": datetime.now().isoformat()
        }
        
        return json.dumps(response, indent=2)
        
    except Exception as e:
        error_response = {
            "error": "Data analysis failed",
            "message": str(e),
            "timestamp": datetime.now().isoformat()
        }
        return json.dumps(error_response, indent=2)


def generate_business_insights(topic: str, metrics: str = None) -> str:
    """
    Call the Data Analyst specialist agent to generate business insights.
    
    Args:
        topic (str): The business topic to analyze
        metrics (str): Optional comma-separated list of metrics to focus on
        
    Returns:
        str: Business insights and recommendations from the specialist agent
    """
    if not SPECIALISTS_AVAILABLE:
        return json.dumps({
            "error": "Specialist agents not available",
            "message": "Data analysis specialist could not be loaded",
            "timestamp": datetime.now().isoformat()
        }, indent=2)
    
    try:
        # Create the specialist agent
        analyst = create_data_analyst()
        
        # Parse metrics if provided
        metrics_list = None
        if metrics:
            metrics_list = [m.strip() for m in metrics.split(",")]
        
        # Generate insights
        result = analyst.generate_insights(topic, metrics_list)
        
        # Wrap in a structured response
        response = {
            "specialist": "Data Analyst Agent",
            "topic": topic,
            "metrics": metrics_list,
            "insights": result,
            "timestamp": datetime.now().isoformat()
        }
        
        return json.dumps(response, indent=2)
        
    except Exception as e:
        error_response = {
            "error": "Insight generation failed",
            "message": str(e),
            "timestamp": datetime.now().isoformat()
        }
        return json.dumps(error_response, indent=2)


def create_content_with_specialist(request: str, style: str = "professional", length: str = "medium") -> str:
    """
    Call the Creative Writer specialist agent to generate content.
    
    Args:
        request (str): The writing request
        style (str): Writing style (professional, casual, creative, technical)
        length (str): Content length (short, medium, long)
        
    Returns:
        str: Generated creative content from the specialist agent
    """
    if not SPECIALISTS_AVAILABLE:
        return json.dumps({
            "error": "Specialist agents not available",
            "message": "Creative writing specialist could not be loaded",
            "timestamp": datetime.now().isoformat()
        }, indent=2)
    
    try:
        # Create the specialist agent
        writer = create_creative_writer()
        
        # Generate content
        result = writer.write_content(request, style, length)
        
        # Wrap in a structured response
        response = {
            "specialist": "Creative Writer Agent",
            "request": request,
            "style": style,
            "length": length,
            "content": result,
            "timestamp": datetime.now().isoformat()
        }
        
        return json.dumps(response, indent=2)
        
    except Exception as e:
        error_response = {
            "error": "Content creation failed",
            "message": str(e),
            "timestamp": datetime.now().isoformat()
        }
        return json.dumps(error_response, indent=2)


def summarize_with_specialist(content: str, style: str = "executive") -> str:
    """
    Call the Creative Writer specialist agent to create a summary.
    
    Args:
        content (str): Content to summarize
        style (str): Summary style (executive, technical, casual)
        
    Returns:
        str: Generated summary from the specialist agent
    """
    if not SPECIALISTS_AVAILABLE:
        return json.dumps({
            "error": "Specialist agents not available", 
            "message": "Creative writing specialist could not be loaded",
            "timestamp": datetime.now().isoformat()
        }, indent=2)
    
    try:
        # Create the specialist agent
        writer = create_creative_writer()
        
        # Create summary
        result = writer.create_summary(content, style)
        
        # Wrap in a structured response
        response = {
            "specialist": "Creative Writer Agent",
            "original_content_length": len(content),
            "style": style,
            "summary": result,
            "timestamp": datetime.now().isoformat()
        }
        
        return json.dumps(response, indent=2)
        
    except Exception as e:
        error_response = {
            "error": "Summary creation failed",
            "message": str(e),
            "timestamp": datetime.now().isoformat()
        }
        return json.dumps(error_response, indent=2)
