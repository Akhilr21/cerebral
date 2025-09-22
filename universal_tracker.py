"""
Universal Agent Tracker - Malleable for ANY agent pattern.
One instantiation, connects to any target agent, pulls entire data flow.
"""
import json
import time
import uuid
import inspect
import functools
from datetime import datetime
from typing import Dict, List, Any, Optional, Union, Callable, Type
from dataclasses import dataclass, asdict
from enum import Enum


class UniversalEventType(Enum):
    """Universal event types for any agent pattern."""
    SESSION_START = "session_start"
    SESSION_END = "session_end"
    AGENT_INIT = "agent_init"
    METHOD_CALL = "method_call"
    METHOD_RESPONSE = "method_response"
    FUNCTION_CALL = "function_call"
    FUNCTION_RESPONSE = "function_response"
    LLM_REQUEST = "llm_request"
    LLM_RESPONSE = "llm_response"
    TOOL_USE = "tool_use"
    TOOL_RESULT = "tool_result"
    ERROR = "error"
    CUSTOM = "custom"


@dataclass
class UniversalEvent:
    """Universal event that can capture any agent interaction."""
    event_id: str
    event_type: UniversalEventType
    timestamp: datetime
    duration_ms: Optional[float] = None
    
    # Universal identifiers
    agent_id: Optional[str] = None
    agent_type: Optional[str] = None
    method_name: Optional[str] = None
    function_name: Optional[str] = None
    
    # Content (flexible)
    input_data: Optional[Any] = None
    output_data: Optional[Any] = None
    metadata: Optional[Dict[str, Any]] = None
    
    # Hierarchy
    parent_event_id: Optional[str] = None
    depth_level: int = 0
    
    # Error handling
    error_info: Optional[Dict[str, Any]] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary with proper serialization."""
        data = asdict(self)
        data['event_type'] = self.event_type.value
        data['timestamp'] = self.timestamp.isoformat()
        
        # Handle complex data serialization
        for key in ['input_data', 'output_data']:
            if data[key] is not None:
                try:
                    json.dumps(data[key])  # Test if serializable
                except (TypeError, ValueError):
                    data[key] = str(data[key])  # Convert to string if not
        
        return data


class UniversalAgentTracker:
    """
    Universal Agent Tracker - Malleable for ANY agent pattern.
    
    Usage:
        tracker = UniversalAgentTracker()
        tracked_agent = tracker.wrap_agent(your_agent)
        # Now all interactions are automatically tracked!
    """
    
    def __init__(self, session_name: str = None):
        """Initialize universal tracker."""
        self.session_id = str(uuid.uuid4())[:8]
        self.session_name = session_name or f"universal_session_{self.session_id}"
        self.events: List[UniversalEvent] = []
        self.active_events: Dict[str, float] = {}
        self.current_depth = 0
        self.parent_stack: List[str] = []
        self.wrapped_objects: Dict[str, Any] = {}
        
        # Start session
        self._track_event(
            UniversalEventType.SESSION_START,
            metadata={"session_name": self.session_name}
        )
        
        print(f"🔍 UniversalAgentTracker initialized - Session: {self.session_name}")
    
    def wrap_agent(self, agent: Any, agent_id: str = None) -> Any:
        """
        Universal agent wrapper - works with ANY agent pattern.
        
        Args:
            agent: Any agent object (LangChain, custom, etc.)
            agent_id: Optional identifier for the agent
            
        Returns:
            Wrapped agent with automatic tracking
        """
        if agent_id is None:
            agent_id = f"{type(agent).__name__}_{len(self.wrapped_objects)}"
        
        # Track agent initialization
        self._track_event(
            UniversalEventType.AGENT_INIT,
            agent_id=agent_id,
            agent_type=type(agent).__name__,
            metadata={
                "agent_class": str(type(agent)),
                "agent_module": type(agent).__module__,
                "agent_attributes": self._get_agent_attributes(agent)
            }
        )
        
        # Create wrapper class dynamically
        wrapper_class = self._create_wrapper_class(type(agent), agent_id)
        wrapped_agent = wrapper_class(agent, self, agent_id)
        
        self.wrapped_objects[agent_id] = wrapped_agent
        return wrapped_agent
    
    def wrap_function(self, func: Callable, function_name: str = None) -> Callable:
        """
        Universal function wrapper - tracks any function.
        
        Args:
            func: Any callable function
            function_name: Optional name for the function
            
        Returns:
            Wrapped function with automatic tracking
        """
        if function_name is None:
            function_name = getattr(func, '__name__', str(func))
        
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            # Start tracking
            event_id = self._track_event(
                UniversalEventType.FUNCTION_CALL,
                function_name=function_name,
                input_data={"args": args, "kwargs": kwargs},
                metadata={"signature": str(inspect.signature(func)) if hasattr(inspect, 'signature') else None}
            )
            
            start_time = time.time()
            self.active_events[event_id] = start_time
            self.current_depth += 1
            self.parent_stack.append(event_id)
            
            try:
                # Execute function
                result = func(*args, **kwargs)
                
                # Track response
                duration = (time.time() - start_time) * 1000
                self._track_event(
                    UniversalEventType.FUNCTION_RESPONSE,
                    function_name=function_name,
                    output_data=result,
                    duration_ms=duration,
                    parent_event_id=event_id
                )
                
                return result
                
            except Exception as e:
                # Track error
                self._track_event(
                    UniversalEventType.ERROR,
                    function_name=function_name,
                    error_info={
                        "error_type": type(e).__name__,
                        "error_message": str(e),
                        "error_traceback": self._get_traceback()
                    },
                    parent_event_id=event_id
                )
                raise
            finally:
                # Cleanup
                if event_id in self.active_events:
                    del self.active_events[event_id]
                if self.parent_stack and self.parent_stack[-1] == event_id:
                    self.parent_stack.pop()
                self.current_depth = max(0, self.current_depth - 1)
        
        return wrapper
    
    def track_llm_call(self, model: str, messages: List[Dict], response: str, 
                      duration_ms: float = None, metadata: Dict = None):
        """Track LLM API calls universally."""
        event_id = self._track_event(
            UniversalEventType.LLM_REQUEST,
            input_data={
                "model": model,
                "messages": messages,
                "message_count": len(messages)
            },
            metadata=metadata or {}
        )
        
        self._track_event(
            UniversalEventType.LLM_RESPONSE,
            output_data={
                "response": response,
                "response_length": len(response)
            },
            duration_ms=duration_ms,
            parent_event_id=event_id,
            metadata={"model": model}
        )
    
    def track_custom_event(self, event_name: str, data: Any = None, 
                          metadata: Dict = None):
        """Track any custom event."""
        self._track_event(
            UniversalEventType.CUSTOM,
            input_data=data,
            metadata={
                "custom_event_name": event_name,
                **(metadata or {})
            }
        )
    
    def auto_discover_and_wrap(self, target_object: Any, prefix: str = "auto") -> Any:
        """
        Automatically discover and wrap all callable methods/functions.
        
        Args:
            target_object: Any object to auto-wrap
            prefix: Prefix for naming wrapped methods
            
        Returns:
            Object with all callables wrapped
        """
        wrapped_methods = {}
        
        # Discover all callable attributes
        for attr_name in dir(target_object):
            if not attr_name.startswith('_'):  # Skip private methods
                attr = getattr(target_object, attr_name)
                if callable(attr):
                    wrapped_methods[attr_name] = self.wrap_function(
                        attr, f"{prefix}_{attr_name}"
                    )
        
        # Create new object with wrapped methods
        class AutoWrappedObject:
            def __init__(self, original, wrapped_methods):
                self._original = original
                for name, wrapped_method in wrapped_methods.items():
                    setattr(self, name, wrapped_method)
                
                # Copy non-callable attributes
                for attr_name in dir(original):
                    if not attr_name.startswith('_') and not callable(getattr(original, attr_name)):
                        setattr(self, attr_name, getattr(original, attr_name))
        
        return AutoWrappedObject(target_object, wrapped_methods)
    
    def get_complete_flow(self) -> Dict[str, Any]:
        """Get complete data flow for the session."""
        return {
            "session_info": {
                "session_id": self.session_id,
                "session_name": self.session_name,
                "total_events": len(self.events),
                "wrapped_objects": list(self.wrapped_objects.keys())
            },
            "flow_summary": self._analyze_flow(),
            "events": [event.to_dict() for event in self.events]
        }
    
    def print_universal_trace(self, show_data: bool = True, max_data_length: int = 200):
        """Print universal trace for any agent pattern."""
        print(f"\n{'='*80}")
        print(f"🔍 UNIVERSAL AGENT TRACE - {self.session_name}")
        print(f"{'='*80}")
        
        for event in self.events:
            indent = "  " * event.depth_level
            timestamp = event.timestamp.strftime("%H:%M:%S.%f")[:-3]
            
            # Universal event display
            if event.event_type == UniversalEventType.SESSION_START:
                print(f"{indent}🎯 [{timestamp}] SESSION START")
                
            elif event.event_type == UniversalEventType.AGENT_INIT:
                print(f"{indent}🤖 [{timestamp}] AGENT INIT: {event.agent_id} ({event.agent_type})")
                
            elif event.event_type == UniversalEventType.METHOD_CALL:
                print(f"{indent}⚡ [{timestamp}] METHOD: {event.method_name}")
                if show_data and event.input_data:
                    data_str = str(event.input_data)[:max_data_length]
                    print(f"{indent}   Input: {data_str}{'...' if len(str(event.input_data)) > max_data_length else ''}")
                    
            elif event.event_type == UniversalEventType.FUNCTION_CALL:
                print(f"{indent}🔧 [{timestamp}] FUNCTION: {event.function_name}")
                
            elif event.event_type == UniversalEventType.LLM_REQUEST:
                print(f"{indent}🧠 [{timestamp}] LLM REQUEST")
                if show_data and event.input_data:
                    print(f"{indent}   Model: {event.input_data.get('model', 'unknown')}")
                    print(f"{indent}   Messages: {event.input_data.get('message_count', 0)}")
                    
            elif event.event_type == UniversalEventType.LLM_RESPONSE:
                print(f"{indent}💭 [{timestamp}] LLM RESPONSE ({event.duration_ms:.1f}ms)" if event.duration_ms else f"{indent}💭 [{timestamp}] LLM RESPONSE")
                
            elif event.event_type == UniversalEventType.ERROR:
                print(f"{indent}❌ [{timestamp}] ERROR: {event.error_info.get('error_message', 'Unknown error') if event.error_info else 'Unknown error'}")
                
            elif event.event_type == UniversalEventType.CUSTOM:
                custom_name = event.metadata.get('custom_event_name', 'Custom') if event.metadata else 'Custom'
                print(f"{indent}⭐ [{timestamp}] CUSTOM: {custom_name}")
        
        print(f"\n{'='*80}")
        flow_summary = self._analyze_flow()
        print("📊 FLOW ANALYSIS:")
        for key, value in flow_summary.items():
            print(f"   {key}: {value}")
        print(f"{'='*80}\n")
    
    def _create_wrapper_class(self, original_class: Type, agent_id: str) -> Type:
        """Dynamically create wrapper class for any agent type."""
        
        class UniversalAgentWrapper:
            def __init__(self, original_agent, tracker, agent_id):
                self._original = original_agent
                self._tracker = tracker
                self._agent_id = agent_id
                
                # Wrap all public methods
                for attr_name in dir(original_agent):
                    if not attr_name.startswith('_'):
                        attr = getattr(original_agent, attr_name)
                        if callable(attr):
                            setattr(self, attr_name, self._wrap_method(attr, attr_name))
                        else:
                            setattr(self, attr_name, attr)
            
            def _wrap_method(self, method, method_name):
                @functools.wraps(method)
                def wrapper(*args, **kwargs):
                    # Track method call
                    event_id = self._tracker._track_event(
                        UniversalEventType.METHOD_CALL,
                        agent_id=self._agent_id,
                        method_name=method_name,
                        input_data={"args": args, "kwargs": kwargs}
                    )
                    
                    start_time = time.time()
                    self._tracker.current_depth += 1
                    self._tracker.parent_stack.append(event_id)
                    
                    try:
                        result = method(*args, **kwargs)
                        
                        # Track response
                        duration = (time.time() - start_time) * 1000
                        self._tracker._track_event(
                            UniversalEventType.METHOD_RESPONSE,
                            agent_id=self._agent_id,
                            method_name=method_name,
                            output_data=result,
                            duration_ms=duration,
                            parent_event_id=event_id
                        )
                        
                        return result
                        
                    except Exception as e:
                        self._tracker._track_event(
                            UniversalEventType.ERROR,
                            agent_id=self._agent_id,
                            method_name=method_name,
                            error_info={
                                "error_type": type(e).__name__,
                                "error_message": str(e)
                            },
                            parent_event_id=event_id
                        )
                        raise
                    finally:
                        if self._tracker.parent_stack and self._tracker.parent_stack[-1] == event_id:
                            self._tracker.parent_stack.pop()
                        self._tracker.current_depth = max(0, self._tracker.current_depth - 1)
                
                return wrapper
        
        return UniversalAgentWrapper
    
    def _track_event(self, event_type: UniversalEventType, **kwargs) -> str:
        """Internal method to track events."""
        event_id = f"{event_type.value}_{len(self.events):04d}_{int(time.time() * 1000) % 10000}"
        
        # Set defaults for required fields
        event_kwargs = {
            "event_id": event_id,
            "event_type": event_type,
            "timestamp": datetime.now(),
            "depth_level": self.current_depth,
            "parent_event_id": self.parent_stack[-1] if self.parent_stack else None,
        }
        
        # Add provided kwargs, avoiding conflicts
        for key, value in kwargs.items():
            if key not in event_kwargs:
                event_kwargs[key] = value
        
        event = UniversalEvent(**event_kwargs)
        
        self.events.append(event)
        return event_id
    
    def _get_agent_attributes(self, agent: Any) -> Dict[str, str]:
        """Get relevant agent attributes for tracking."""
        attrs = {}
        for attr_name in dir(agent):
            if not attr_name.startswith('_'):
                try:
                    attr_value = getattr(agent, attr_name)
                    if not callable(attr_value):
                        attrs[attr_name] = str(attr_value)[:100]  # Truncate long values
                except:
                    attrs[attr_name] = "<unable to access>"
        return attrs
    
    def _analyze_flow(self) -> Dict[str, Any]:
        """Analyze the complete flow."""
        event_counts = {}
        agents_used = set()
        methods_called = set()
        functions_called = set()
        total_duration = 0
        
        for event in self.events:
            event_type = event.event_type.value
            event_counts[event_type] = event_counts.get(event_type, 0) + 1
            
            if event.agent_id:
                agents_used.add(event.agent_id)
            if event.method_name:
                methods_called.add(event.method_name)
            if event.function_name:
                functions_called.add(event.function_name)
            if event.duration_ms:
                total_duration += event.duration_ms
        
        return {
            "Total Events": len(self.events),
            "Event Types": dict(event_counts),
            "Agents Used": list(agents_used),
            "Methods Called": list(methods_called),
            "Functions Called": list(functions_called),
            "Total Duration (ms)": round(total_duration, 2)
        }
    
    def _get_traceback(self) -> str:
        """Get current traceback as string."""
        import traceback
        return traceback.format_exc()
    
    def export_flow(self, filename: str = None) -> str:
        """Export complete flow to JSON."""
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"universal_flow_{self.session_name}_{timestamp}.json"
        
        with open(filename, 'w') as f:
            json.dump(self.get_complete_flow(), f, indent=2)
        
        print(f"📄 Universal flow exported to: {filename}")
        return filename


# Convenience function for one-line usage
def track_agent(agent: Any, session_name: str = None) -> tuple:
    """
    One-line universal agent tracking.
    
    Usage:
        tracked_agent, tracker = track_agent(your_agent)
    """
    tracker = UniversalAgentTracker(session_name)
    tracked_agent = tracker.wrap_agent(agent)
    return tracked_agent, tracker
