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
    """Generic OpenAI-compatible provider (OpenRouter, Kimi Code, etc.)."""

    def __init__(
        self,
        model: Optional[str] = None,
        api_key: Optional[str] = None,
        base_url: Optional[str] = None,
    ):
        """
        Initialize provider with environment variable fallbacks.

        Environment variables:
        - PICOC_API_KEY or OPENROUTER_API_KEY: API key
        - PICOC_BASE_URL: Base URL (default: https://openrouter.ai/api/v1)
        - PICOC_MODEL: Model name (default: arcee-ai/trinity-large-preview:free)
        - OPENROUTER_SITE_URL: Site URL for OpenRouter attribution
        - OPENROUTER_APP_NAME: App name for OpenRouter attribution
        """
        from openai import OpenAI

        # API key: parameter > PICOC_API_KEY > OPENROUTER_API_KEY
        api_key = api_key or os.environ.get("PICOC_API_KEY") or os.environ.get("OPENROUTER_API_KEY")
        if not api_key:
            raise ValueError(
                "API key required. Set PICOC_API_KEY or OPENROUTER_API_KEY environment variable."
            )

        # Base URL: parameter > PICOC_BASE_URL > default (OpenRouter)
        base_url = base_url or os.environ.get(
            "PICOC_BASE_URL", "https://openrouter.ai/api/v1"
        )

        # Model: parameter > PICOC_MODEL > default
        self.model = model or os.environ.get(
            "PICOC_MODEL", "anthropic/claude-3.5-sonnet"
        )

        # Build headers
        headers = {}
        if "openrouter.ai" in base_url:
            # OpenRouter-specific headers
            site_url = os.environ.get("OPENROUTER_SITE_URL", "https://example.com")
            app_name = os.environ.get("OPENROUTER_APP_NAME", "PicoClaw")
            headers["HTTP-Referer"] = site_url
            headers["X-Title"] = app_name

        self.client = OpenAI(
            base_url=base_url,
            api_key=api_key,
            default_headers=headers if headers else None,
        )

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


class AnthropicCompatProvider:
    """Anthropic-compatible provider (for Kimi Code, Claude, etc.)."""

    def __init__(
        self,
        model: Optional[str] = None,
        api_key: Optional[str] = None,
        base_url: Optional[str] = None,
    ):
        """
        Initialize provider with environment variable fallbacks.

        Environment variables:
        - PICOC_API_KEY or ANTHROPIC_API_KEY: API key
        - PICOC_BASE_URL: Base URL (default: https://api.anthropic.com)
        - PICOC_MODEL: Model name (default: claude-3-5-sonnet-20241022)
        """
        import anthropic

        # API key: parameter > PICOC_API_KEY > ANTHROPIC_API_KEY
        api_key = api_key or os.environ.get("PICOC_API_KEY") or os.environ.get("ANTHROPIC_API_KEY")
        if not api_key:
            raise ValueError(
                "API key required. Set PICOC_API_KEY or ANTHROPIC_API_KEY environment variable."
            )

        # Base URL: parameter > PICOC_BASE_URL > default (Anthropic)
        base_url = base_url or os.environ.get("PICOC_BASE_URL")

        # Model: parameter > PICOC_MODEL > default
        self.model = model or os.environ.get(
            "PICOC_MODEL", "claude-3-5-sonnet-20241022"
        )

        # Initialize Anthropic client
        kwargs = {"api_key": api_key}
        if base_url:
            kwargs["base_url"] = base_url

        self.client = anthropic.Anthropic(**kwargs)

    def chat(self, messages: List[Message], tools: List[ToolDefinition]) -> LLMResponse:
        """Send chat request using Anthropic-compatible API."""
        # Separate system message from conversation
        system_message = None
        conversation = []

        for msg in messages:
            if msg.role == "system":
                system_message = msg.content
            else:
                conversation.append({
                    "role": msg.role,
                    "content": msg.content,
                })

        # Convert tools to Anthropic format
        anthropic_tools = [
            {
                "name": tool.name,
                "description": tool.description,
                "input_schema": tool.input_schema,
            }
            for tool in tools
        ]

        # Build API call arguments
        kwargs = {
            "model": self.model,
            "messages": conversation,
            "max_tokens": 4096,
        }
        if system_message:
            kwargs["system"] = system_message
        if anthropic_tools:
            kwargs["tools"] = anthropic_tools

        response = self.client.messages.create(**kwargs)

        # Extract content and tool calls
        content = None
        tool_calls = []

        for block in response.content:
            if block.type == "text":
                content = block.text
            elif block.type == "tool_use":
                import json
                tool_calls.append(
                    ToolCall(
                        id=block.id,
                        name=block.name,
                        arguments=json.dumps(block.input),
                    )
                )

        return LLMResponse(content=content, tool_calls=tool_calls)
