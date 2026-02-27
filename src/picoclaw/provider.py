"""LLM Provider interface and OpenRouter implementation."""

from dataclasses import dataclass
from typing import List, Dict, Any, Optional, Protocol
import os


@dataclass
class Message:
    role: str  # "user", "assistant", "system"
    content: str


@dataclass
class ToolCall:
    id: str
    name: str
    arguments: str  # JSON string


@dataclass
class LLMResponse:
    content: Optional[str]
    tool_calls: List[ToolCall]


@dataclass
class ToolDefinition:
    name: str
    description: str
    input_schema: Dict[str, Any]  # JSON Schema


class Provider(Protocol):
    """Protocol for LLM providers."""

    def chat(self, messages: List[Message], tools: List[ToolDefinition]) -> LLMResponse:
        """Send chat request to LLM and return response."""
        ...


class OpenRouterProvider:
    """OpenRouter provider using OpenAI-compatible API."""

    def __init__(self, model: str = "arcee-ai/trinity-large-preview:free"):
        """Initialize with API key from environment."""
        from openai import OpenAI

        api_key = os.environ.get("OPENROUTER_API_KEY")
        if not api_key:
            raise ValueError("OPENROUTER_API_KEY environment variable required")

        site_url = os.environ.get("OPENROUTER_SITE_URL", "https://example.com")
        app_name = os.environ.get("OPENROUTER_APP_NAME", "PicoClaw")

        self.client = OpenAI(
            base_url="https://openrouter.ai/api/v1",
            api_key=api_key,
            default_headers={
                "HTTP-Referer": site_url,
                "X-Title": app_name,
            },
        )
        self.model = model

    def chat(self, messages: List[Message], tools: List[ToolDefinition]) -> LLMResponse:
        """Send chat request to OpenRouter."""
        # Convert messages to OpenAI format
        openai_messages = [
            {"role": msg.role, "content": msg.content} for msg in messages
        ]

        # Convert tools to OpenAI format
        openai_tools = [
            {
                "type": "function",
                "function": {
                    "name": tool.name,
                    "description": tool.description,
                    "parameters": tool.input_schema,
                },
            }
            for tool in tools
        ]

        # Make API call
        kwargs = {
            "model": self.model,
            "messages": openai_messages,
        }
        if openai_tools:
            kwargs["tools"] = openai_tools

        response = self.client.chat.completions.create(**kwargs)

        # Extract content and tool calls
        choice = response.choices[0]
        message = choice.message

        content = message.content
        tool_calls = []

        if message.tool_calls:
            for tc in message.tool_calls:
                tool_calls.append(
                    ToolCall(
                        id=tc.id,
                        name=tc.function.name,
                        arguments=tc.function.arguments,
                    )
                )

        return LLMResponse(content=content, tool_calls=tool_calls)
