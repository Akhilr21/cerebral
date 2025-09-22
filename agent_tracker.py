"""
Comprehensive tracking system for multi-agent orchestration.
Tracks every tool call, system prompt, and response across all agents.
"""
import json
import time
import uuid
from datetime import datetime
from typing import Dict, List, Any, Optional, Union
from dataclasses import dataclass, asdict
from enum import Enum


class EventType(Enum):
    """Types of events that can be tracked."""
    ORCHESTRATOR_START = "orchestrator_start"
    ORCHESTRATOR_END = "orchestrator_end"
    FUNCTION_CALL = "function_call"
    FUNCTION_RESPONSE = "function_response"
    AGENT_CREATED = "agent_created"
    AGENT_PROMPT = "agent_prompt"
    AGENT_RESPONSE = "agent_response"
    ERROR = "error"


@dataclass
class TrackingEvent:
    """Represents a single tracking event."""
    event_id: str
    event_type: EventType
    timestamp: datetime
    duration_ms: Optional[float]
    
    # Agent/Function identification
    agent_name: Optional[str] = None
    function_name: Optional[str] = None
    
    # Content
    system_prompt: Optional[str] = None
    user_input: Optional[str] = None
    function_args: Optional[Dict[str, Any]] = None
    response: Optional[str] = None
    
    # Metadata
    parent_event_id: Optional[str] = None
    depth_level: int = 0
    error_message: Optional[str] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for JSON serialization."""
        data = asdict(self)
        data['event_type'] = self.event_type.value
        data['timestamp'] = self.timestamp.isoformat()
        return data


class AgentTracker:
    """
    Comprehensive tracking system for multi-agent orchestration.
    
    Usage:
        tracker = AgentTracker()
        # Tracker automatically captures all agent interactions
    """
    
    def __init__(self, session_name: str = None):
        """Initialize the tracking system."""
        self.session_id = str(uuid.uuid4())[:8]
        self.session_name = session_name or f"session_{self.session_id}"
        self.events: List[TrackingEvent] = []
        self.active_events: Dict[str, float] = {}  # event_id -> start_time
        self.current_depth = 0
        self.parent_stack: List[str] = []
        
        print(f"🔍 AgentTracker initialized - Session: {self.session_name}")
    
    def start_orchestrator(self, user_query: str) -> str:
        """Track the start of orchestrator processing."""
        event_id = self._generate_event_id("orch")
        
        event = TrackingEvent(
            event_id=event_id,
            event_type=EventType.ORCHESTRATOR_START,
            timestamp=datetime.now(),
            duration_ms=None,
            user_input=user_query,
            depth_level=self.current_depth
        )
        
        self.events.append(event)
        self.active_events[event_id] = time.time()
        self.parent_stack.append(event_id)
        
        return event_id
    
    def end_orchestrator(self, orchestrator_id: str, final_response: str):
        """Track the end of orchestrator processing."""
        if orchestrator_id in self.active_events:
            duration = (time.time() - self.active_events[orchestrator_id]) * 1000
            del self.active_events[orchestrator_id]
        else:
            duration = None
        
        if self.parent_stack and self.parent_stack[-1] == orchestrator_id:
            self.parent_stack.pop()
        
        event = TrackingEvent(
            event_id=self._generate_event_id("orch_end"),
            event_type=EventType.ORCHESTRATOR_END,
            timestamp=datetime.now(),
            duration_ms=duration,
            response=final_response,
            parent_event_id=orchestrator_id,
            depth_level=self.current_depth
        )
        
        self.events.append(event)
    
    def track_function_call(self, function_name: str, args: Dict[str, Any]) -> str:
        """Track a function call."""
        event_id = self._generate_event_id("func")
        parent_id = self.parent_stack[-1] if self.parent_stack else None
        
        event = TrackingEvent(
            event_id=event_id,
            event_type=EventType.FUNCTION_CALL,
            timestamp=datetime.now(),
            duration_ms=None,
            function_name=function_name,
            function_args=args,
            parent_event_id=parent_id,
            depth_level=self.current_depth
        )
        
        self.events.append(event)
        self.active_events[event_id] = time.time()
        self.parent_stack.append(event_id)
        self.current_depth += 1
        
        return event_id
    
    def track_function_response(self, function_call_id: str, response: str):
        """Track a function response."""
        if function_call_id in self.active_events:
            duration = (time.time() - self.active_events[function_call_id]) * 1000
            del self.active_events[function_call_id]
        else:
            duration = None
        
        if self.parent_stack and self.parent_stack[-1] == function_call_id:
            self.parent_stack.pop()
            self.current_depth = max(0, self.current_depth - 1)
        
        event = TrackingEvent(
            event_id=self._generate_event_id("func_resp"),
            event_type=EventType.FUNCTION_RESPONSE,
            timestamp=datetime.now(),
            duration_ms=duration,
            response=response,
            parent_event_id=function_call_id,
            depth_level=self.current_depth
        )
        
        self.events.append(event)
    
    def track_agent_creation(self, agent_name: str, system_prompt: str) -> str:
        """Track the creation of a specialist agent."""
        event_id = self._generate_event_id("agent")
        parent_id = self.parent_stack[-1] if self.parent_stack else None
        
        event = TrackingEvent(
            event_id=event_id,
            event_type=EventType.AGENT_CREATED,
            timestamp=datetime.now(),
            duration_ms=None,
            agent_name=agent_name,
            system_prompt=system_prompt,
            parent_event_id=parent_id,
            depth_level=self.current_depth
        )
        
        self.events.append(event)
        return event_id
    
    def track_agent_interaction(self, agent_name: str, user_input: str, response: str, duration_ms: float = None):
        """Track an agent interaction (prompt + response)."""
        parent_id = self.parent_stack[-1] if self.parent_stack else None
        
        # Track the prompt
        prompt_event = TrackingEvent(
            event_id=self._generate_event_id("prompt"),
            event_type=EventType.AGENT_PROMPT,
            timestamp=datetime.now(),
            duration_ms=None,
            agent_name=agent_name,
            user_input=user_input,
            parent_event_id=parent_id,
            depth_level=self.current_depth
        )
        
        # Track the response
        response_event = TrackingEvent(
            event_id=self._generate_event_id("resp"),
            event_type=EventType.AGENT_RESPONSE,
            timestamp=datetime.now(),
            duration_ms=duration_ms,
            agent_name=agent_name,
            response=response,
            parent_event_id=prompt_event.event_id,
            depth_level=self.current_depth
        )
        
        self.events.extend([prompt_event, response_event])
    
    def track_error(self, error_message: str, context: str = None):
        """Track an error."""
        parent_id = self.parent_stack[-1] if self.parent_stack else None
        
        event = TrackingEvent(
            event_id=self._generate_event_id("error"),
            event_type=EventType.ERROR,
            timestamp=datetime.now(),
            duration_ms=None,
            error_message=error_message,
            user_input=context,
            parent_event_id=parent_id,
            depth_level=self.current_depth
        )
        
        self.events.append(event)
    
    def get_session_summary(self) -> Dict[str, Any]:
        """Get a summary of the tracking session."""
        total_events = len(self.events)
        event_types = {}
        agents_used = set()
        functions_called = set()
        total_duration = 0
        
        for event in self.events:
            event_type = event.event_type.value
            event_types[event_type] = event_types.get(event_type, 0) + 1
            
            if event.agent_name:
                agents_used.add(event.agent_name)
            if event.function_name:
                functions_called.add(event.function_name)
            if event.duration_ms:
                total_duration += event.duration_ms
        
        return {
            "session_id": self.session_id,
            "session_name": self.session_name,
            "total_events": total_events,
            "event_types": event_types,
            "agents_used": list(agents_used),
            "functions_called": list(functions_called),
            "total_duration_ms": total_duration,
            "session_start": self.events[0].timestamp.isoformat() if self.events else None,
            "session_end": self.events[-1].timestamp.isoformat() if self.events else None
        }
    
    def print_trace(self, show_responses: bool = True, max_response_length: int = 200):
        """Print a formatted trace of all events."""
        print(f"\n{'='*80}")
        print(f"🔍 AGENT TRACE - Session: {self.session_name}")
        print(f"{'='*80}")
        
        for event in self.events:
            indent = "  " * event.depth_level
            timestamp = event.timestamp.strftime("%H:%M:%S.%f")[:-3]
            
            # Event header
            if event.event_type == EventType.ORCHESTRATOR_START:
                print(f"{indent}🎯 [{timestamp}] ORCHESTRATOR START")
                print(f"{indent}   Query: {event.user_input}")
            
            elif event.event_type == EventType.ORCHESTRATOR_END:
                print(f"{indent}🏁 [{timestamp}] ORCHESTRATOR END ({event.duration_ms:.1f}ms)")
                if show_responses and event.response:
                    response = event.response[:max_response_length]
                    if len(event.response) > max_response_length:
                        response += "..."
                    print(f"{indent}   Final Response: {response}")
            
            elif event.event_type == EventType.FUNCTION_CALL:
                print(f"{indent}⚡ [{timestamp}] FUNCTION CALL: {event.function_name}")
                if event.function_args:
                    print(f"{indent}   Args: {json.dumps(event.function_args, indent=2)}")
            
            elif event.event_type == EventType.FUNCTION_RESPONSE:
                print(f"{indent}✅ [{timestamp}] FUNCTION RESPONSE ({event.duration_ms:.1f}ms)")
                if show_responses and event.response:
                    response = event.response[:max_response_length]
                    if len(event.response) > max_response_length:
                        response += "..."
                    print(f"{indent}   Response: {response}")
            
            elif event.event_type == EventType.AGENT_CREATED:
                print(f"{indent}🤖 [{timestamp}] AGENT CREATED: {event.agent_name}")
                if event.system_prompt:
                    prompt = event.system_prompt[:100] + "..." if len(event.system_prompt) > 100 else event.system_prompt
                    print(f"{indent}   System Prompt: {prompt}")
            
            elif event.event_type == EventType.AGENT_PROMPT:
                print(f"{indent}💬 [{timestamp}] AGENT PROMPT: {event.agent_name}")
                print(f"{indent}   Input: {event.user_input}")
            
            elif event.event_type == EventType.AGENT_RESPONSE:
                print(f"{indent}🎭 [{timestamp}] AGENT RESPONSE: {event.agent_name} ({event.duration_ms:.1f}ms)" if event.duration_ms else f"{indent}🎭 [{timestamp}] AGENT RESPONSE: {event.agent_name}")
                if show_responses and event.response:
                    response = event.response[:max_response_length]
                    if len(event.response) > max_response_length:
                        response += "..."
                    print(f"{indent}   Response: {response}")
            
            elif event.event_type == EventType.ERROR:
                print(f"{indent}❌ [{timestamp}] ERROR: {event.error_message}")
                if event.user_input:
                    print(f"{indent}   Context: {event.user_input}")
        
        print(f"\n{'='*80}")
        summary = self.get_session_summary()
        print(f"📊 SESSION SUMMARY:")
        print(f"   Total Events: {summary['total_events']}")
        print(f"   Agents Used: {', '.join(summary['agents_used']) if summary['agents_used'] else 'None'}")
        print(f"   Functions Called: {', '.join(summary['functions_called']) if summary['functions_called'] else 'None'}")
        print(f"   Total Duration: {summary['total_duration_ms']:.1f}ms")
        print(f"{'='*80}\n")
    
    def export_to_json(self, filename: str = None) -> str:
        """Export tracking data to JSON file."""
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"agent_trace_{self.session_name}_{timestamp}.json"
        
        export_data = {
            "session_summary": self.get_session_summary(),
            "events": [event.to_dict() for event in self.events]
        }
        
        with open(filename, 'w') as f:
            json.dump(export_data, f, indent=2)
        
        print(f"📄 Trace exported to: {filename}")
        return filename
    
    def _generate_event_id(self, prefix: str) -> str:
        """Generate a unique event ID."""
        return f"{prefix}_{len(self.events):04d}_{int(time.time() * 1000) % 10000}"


# Global tracker instance - can be set by user
_global_tracker: Optional[AgentTracker] = None


def set_global_tracker(tracker: AgentTracker):
    """Set the global tracker instance."""
    global _global_tracker
    _global_tracker = tracker


def get_global_tracker() -> Optional[AgentTracker]:
    """Get the global tracker instance."""
    return _global_tracker


def track_if_enabled(func):
    """Decorator to conditionally track function calls."""
    def wrapper(*args, **kwargs):
        tracker = get_global_tracker()
        if tracker:
            # Extract function name and args for tracking
            func_name = func.__name__
            func_args = {
                'args': args,
                'kwargs': kwargs
            }
            
            # Start tracking
            call_id = tracker.track_function_call(func_name, func_args)
            
            try:
                # Execute function
                start_time = time.time()
                result = func(*args, **kwargs)
                duration = (time.time() - start_time) * 1000
                
                # Track response
                tracker.track_function_response(call_id, str(result)[:500])
                
                return result
            except Exception as e:
                tracker.track_error(str(e), f"Function: {func_name}")
                raise
        else:
            return func(*args, **kwargs)
    
    return wrapper
