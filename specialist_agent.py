"""
Specialist agent that performs data analysis tasks with its own system prompt.
This agent can be called by the main agent as a function.
"""
import os
import json
import time
from typing import Dict, List, Any, Optional
from dotenv import load_dotenv

# Import tracking system
try:
    from agent_tracker import get_global_tracker
    TRACKING_AVAILABLE = True
except ImportError:
    TRACKING_AVAILABLE = False
    get_global_tracker = lambda: None

# Load environment variables
load_dotenv()

try:
    import openai
except ImportError:
    print("Installing openai package...")
    import subprocess
    subprocess.check_call(["pip", "install", "openai"])
    import openai


class DataAnalystAgent:
    """
    A specialist agent that performs data analysis tasks with its own system prompt.
    """
    
    def __init__(self, openai_api_key: str = None):
        """Initialize the data analyst agent."""
        # Set API key
        if openai_api_key:
            self.api_key = openai_api_key
        else:
            self.api_key = os.getenv("OPENAI_API_KEY")
        
        if not self.api_key or self.api_key == "your_openai_api_key_here":
            raise ValueError("OpenAI API key required for Data Analyst Agent")
        
        # Initialize OpenAI client
        self.client = openai.OpenAI(api_key=self.api_key)
        
        # Specialist system prompt
        self.system_prompt = """You are a Senior Data Analyst AI with expertise in:
- Statistical analysis and interpretation
- Data visualization recommendations
- Trend identification and forecasting
- Business intelligence insights
- Data quality assessment
- Performance metrics analysis

Your responses should be:
- Analytical and data-driven
- Include specific recommendations
- Mention relevant statistical concepts when appropriate
- Suggest visualizations or further analysis steps
- Be concise but thorough

Always structure your analysis with:
1. Key Findings
2. Statistical Insights
3. Recommendations
4. Next Steps (if applicable)

You have access to mock data and can simulate analysis results for demonstration purposes."""
        
        # Track agent creation
        tracker = get_global_tracker()
        if tracker:
            tracker.track_agent_creation("Data Analyst Agent", self.system_prompt)

    def analyze_data(self, query: str, data_context: str = None) -> str:
        """
        Perform data analysis based on the query.
        
        Args:
            query (str): The analysis question or request
            data_context (str): Optional context about the data
            
        Returns:
            str: Analysis results and recommendations
        """
        tracker = get_global_tracker()
        
        try:
            # Prepare the analysis prompt
            full_prompt = f"""
            Analysis Request: {query}
            
            {f'Data Context: {data_context}' if data_context else ''}
            
            Please provide a comprehensive data analysis response following your structured format.
            If no actual data is provided, simulate realistic analysis results for demonstration.
            """
            
            messages = [
                {"role": "system", "content": self.system_prompt},
                {"role": "user", "content": full_prompt}
            ]
            
            # Track the interaction
            start_time = time.time()
            
            # Make API call
            response = self.client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=messages,
                temperature=0.3,  # Slightly higher for more creative analysis
                max_tokens=800
            )
            
            duration_ms = (time.time() - start_time) * 1000
            result = response.choices[0].message.content
            
            # Track the interaction
            if tracker:
                tracker.track_agent_interaction(
                    "Data Analyst Agent", 
                    full_prompt, 
                    result, 
                    duration_ms
                )
            
            return result
            
        except Exception as e:
            error_msg = f"Error in data analysis: {str(e)}"
            if tracker:
                tracker.track_error(error_msg, f"Data analysis query: {query}")
            return error_msg

    def generate_insights(self, topic: str, metrics: List[str] = None) -> str:
        """
        Generate business insights for a given topic.
        
        Args:
            topic (str): The business topic to analyze
            metrics (List[str]): Optional list of specific metrics to focus on
            
        Returns:
            str: Business insights and recommendations
        """
        try:
            metrics_context = ""
            if metrics:
                metrics_context = f"Focus on these metrics: {', '.join(metrics)}"
            
            messages = [
                {"role": "system", "content": self.system_prompt},
                {
                    "role": "user",
                    "content": f"""
                    Generate business insights for: {topic}
                    {metrics_context}
                    
                    Provide actionable insights that would help business decision-making.
                    Include mock data points and trends for demonstration.
                    """
                }
            ]
            
            response = self.client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=messages,
                temperature=0.4,
                max_tokens=800
            )
            
            return response.choices[0].message.content
            
        except Exception as e:
            return f"Error generating insights: {str(e)}"


class CreativeWriterAgent:
    """
    A specialist agent that performs creative writing tasks with its own system prompt.
    """
    
    def __init__(self, openai_api_key: str = None):
        """Initialize the creative writer agent."""
        # Set API key
        if openai_api_key:
            self.api_key = openai_api_key
        else:
            self.api_key = os.getenv("OPENAI_API_KEY")
        
        if not self.api_key or self.api_key == "your_openai_api_key_here":
            raise ValueError("OpenAI API key required for Creative Writer Agent")
        
        # Initialize OpenAI client
        self.client = openai.OpenAI(api_key=self.api_key)
        
        # Specialist system prompt
        self.system_prompt = """You are a Creative Writing AI with expertise in:
- Storytelling and narrative structure
- Character development
- Creative content generation
- Marketing copy and content
- Blog posts and articles
- Script writing and dialogue

Your writing style should be:
- Engaging and compelling
- Appropriate to the requested tone and audience
- Well-structured with clear flow
- Creative yet professional
- Adaptable to different formats and purposes

Always consider:
- Target audience
- Desired tone and style
- Purpose of the content
- Length requirements
- Call-to-action (if applicable)

You excel at transforming dry information into engaging, readable content."""
        
        # Track agent creation
        tracker = get_global_tracker()
        if tracker:
            tracker.track_agent_creation("Creative Writer Agent", self.system_prompt)

    def write_content(self, request: str, style: str = "professional", length: str = "medium") -> str:
        """
        Generate creative content based on the request.
        
        Args:
            request (str): The writing request
            style (str): Writing style (professional, casual, creative, technical)
            length (str): Content length (short, medium, long)
            
        Returns:
            str: Generated creative content
        """
        try:
            length_guide = {
                "short": "Keep it concise, 1-2 paragraphs",
                "medium": "Standard length, 3-5 paragraphs", 
                "long": "Comprehensive piece, 6+ paragraphs"
            }
            
            messages = [
                {"role": "system", "content": self.system_prompt},
                {
                    "role": "user",
                    "content": f"""
                    Writing Request: {request}
                    Style: {style}
                    Length: {length} ({length_guide.get(length, 'medium length')})
                    
                    Please create engaging, well-structured content that fulfills this request.
                    """
                }
            ]
            
            response = self.client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=messages,
                temperature=0.7,  # Higher temperature for creativity
                max_tokens=1000
            )
            
            return response.choices[0].message.content
            
        except Exception as e:
            return f"Error in content generation: {str(e)}"

    def create_summary(self, content: str, style: str = "executive") -> str:
        """
        Create a summary of provided content.
        
        Args:
            content (str): Content to summarize
            style (str): Summary style (executive, technical, casual)
            
        Returns:
            str: Generated summary
        """
        try:
            messages = [
                {"role": "system", "content": self.system_prompt},
                {
                    "role": "user",
                    "content": f"""
                    Please create a {style} summary of the following content:
                    
                    {content}
                    
                    Make it engaging and capture the key points effectively.
                    """
                }
            ]
            
            response = self.client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=messages,
                temperature=0.5,
                max_tokens=600
            )
            
            return response.choices[0].message.content
            
        except Exception as e:
            return f"Error creating summary: {str(e)}"


# Factory functions
def create_data_analyst(openai_api_key: str = None) -> DataAnalystAgent:
    """Create a data analyst agent instance."""
    return DataAnalystAgent(openai_api_key)

def create_creative_writer(openai_api_key: str = None) -> CreativeWriterAgent:
    """Create a creative writer agent instance."""
    return CreativeWriterAgent(openai_api_key)
