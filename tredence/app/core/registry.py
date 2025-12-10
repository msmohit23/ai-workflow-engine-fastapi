from typing import Callable, Dict, Any, Tuple

# Type definition for a tool function
# Input: (state: Dict[str, Any], config: Dict[str, Any])
# Output: updated state (Dict[str, Any])
ToolFunction = Callable[[Dict[str, Any], Dict[str, Any]], Dict[str, Any]]

class ToolRegistry:
    """
    Registry for workflow tools.
    """
    _tools: Dict[str, ToolFunction] = {}

    @classmethod
    def register(cls, name: str, func: ToolFunction) -> None:
        """Register a tool with a given name."""
        cls._tools[name] = func

    @classmethod
    def get(cls, name: str) -> ToolFunction:
        """Retrieve a tool by name."""
        if name not in cls._tools:
            raise KeyError(f"Tool '{name}' not found in registry.")
        return cls._tools[name]

    @classmethod
    def list_tools(cls) -> Dict[str, ToolFunction]:
        return cls._tools

def register_tool(name: str):
    """Decorator to register a function as a tool."""
    def decorator(func: ToolFunction):
        ToolRegistry.register(name, func)
        return func
    return decorator
