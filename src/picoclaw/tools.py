"""Tool framework and registry."""

from abc import ABC, abstractmethod
from typing import Dict, Any, List, Optional


class Tool(ABC):
    """Abstract base class for tools."""

    @abstractmethod
    def name(self) -> str:
        """Return the tool name."""
        ...

    @abstractmethod
    def description(self) -> str:
        """Return the tool description."""
        ...

    @abstractmethod
    def schema(self) -> Dict[str, Any]:
        """Return the JSON Schema for tool parameters."""
        ...

    @abstractmethod
    def execute(self, args: Dict[str, Any]) -> str:
        """Execute the tool with given arguments."""
        ...

    def to_definition(self) -> "ToolDefinition":
        """Convert to ToolDefinition for the provider."""
        from picoclaw.provider import ToolDefinition

        return ToolDefinition(
            name=self.name(),
            description=self.description(),
            input_schema=self.schema(),
        )


class ToolRegistry:
    """Registry for managing tools."""

    def __init__(self):
        self._tools: Dict[str, Tool] = {}

    def register(self, tool: Tool) -> None:
        """Register a tool."""
        self._tools[tool.name()] = tool

    def get(self, name: str) -> Optional[Tool]:
        """Get a tool by name."""
        return self._tools.get(name)

    def all(self) -> List[Tool]:
        """Get all registered tools."""
        return list(self._tools.values())
