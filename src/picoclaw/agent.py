"""Core agent loop."""

import json
from typing import Optional


class Agent:
    """Agent that orchestrates LLM calls and tool execution."""

    SYSTEM_PROMPT = """You are PicoClaw, an AI assistant that can use tools to help the user.

You have access to the following tools:
- read_file: Read contents of a file
- write_file: Write content to a file
- execute: Execute a shell command

Use tools when needed. Be concise."""

    def __init__(self, provider, max_iterations: int = 10):
        """Initialize agent with provider and settings."""
        self.provider = provider
        self.tools = ToolRegistry()
        self.max_iterations = max_iterations

    def run(self, user_message: str) -> str:
        """
        Run the agent loop.

        1. Build messages: system prompt + user message
        2. Get tools from registry
        3. Loop up to max_iterations:
           a. Call provider.chat
           b. If no tool calls, return content
           c. If tool calls, execute and append results
        4. Return error if max iterations reached
        """
        from picoclaw.provider import Message

        # Initialize conversation
        messages = [
            Message(role="system", content=self.SYSTEM_PROMPT),
            Message(role="user", content=user_message),
        ]

        # Get tool definitions
        tool_definitions = [tool.to_definition() for tool in self.tools.all()]

        # Main loop
        for iteration in range(self.max_iterations):
            # Call LLM
            response = self.provider.chat(messages, tool_definitions)

            # If no tool calls, return the content
            if not response.tool_calls:
                return response.content or "No response from LLM"

            # Handle tool calls
            assistant_content = response.content or ""
            if response.tool_calls:
                # Build tool call description for assistant message
                tool_call_desc = []
                for tc in response.tool_calls:
                    tool_call_desc.append(f"Calling tool: {tc.name}")
                if tool_call_desc:
                    assistant_content += "\n" + "\n".join(tool_call_desc)

            # Add assistant message to conversation
            messages.append(
                Message(role="assistant", content=assistant_content)
            )

            # Execute tool calls and add results
            for tool_call in response.tool_calls:
                tool = self.tools.get(tool_call.name)
                if tool:
                    try:
                        args = json.loads(tool_call.arguments)
                        result = tool.execute(args)
                    except json.JSONDecodeError as e:
                        result = f"Error: Invalid arguments JSON: {e}"
                    except Exception as e:
                        result = f"Error executing tool: {e}"
                else:
                    result = f"Error: Unknown tool: {tool_call.name}"

                # Add tool result to conversation
                messages.append(
                    Message(
                        role="user",
                        content=f"Tool result for {tool_call.name}: {result}",
                    )
                )

        return "Error: Maximum iterations reached"


# Import at end to avoid circular dependency
from picoclaw.tools import ToolRegistry
