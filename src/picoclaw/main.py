"""CLI entry point for PicoClaw."""

import argparse
import os
import sys

from dotenv import load_dotenv


def main():
    # Load .env file if present
    load_dotenv()
    """Main entry point."""
    parser = argparse.ArgumentParser(description="PicoClaw MVP - Ultra-tiny AI agent")
    parser.add_argument(
        "-m", "--message", required=True, help="Message to send to the agent"
    )
    args = parser.parse_args()

    # Import here to allow early arg parsing even if imports fail
    from picoclaw.provider import OpenRouterProvider, AnthropicCompatProvider
    from picoclaw.agent import Agent
    from picoclaw.tools_filesystem import ReadFileTool, WriteFileTool
    from picoclaw.tools_shell import ExecuteTool

    provider_type = os.environ.get("PICOC_PROVIDER", "openrouter").lower()

    # Create provider based on PICOC_PROVIDER
    if provider_type in ("anthropic", "kimi", "kimi-code"):
        # Anthropic-compatible: Kimi Code, Claude
        api_key = os.environ.get("ANTHROPIC_API_KEY") or os.environ.get("PICOC_API_KEY")
        if not api_key:
            print("Error: ANTHROPIC_API_KEY or PICOC_API_KEY required for anthropic provider", file=sys.stderr)
            sys.exit(1)

        # Auto-configure for Kimi Code
        if provider_type in ("kimi", "kimi-code"):
            base_url = os.environ.get("PICOC_BASE_URL", "https://api.kimi.com/coding")
            model = os.environ.get("PICOC_MODEL", "kimi-for-coding")
        else:
            base_url = os.environ.get("PICOC_BASE_URL")
            model = os.environ.get("PICOC_MODEL")

        provider = AnthropicCompatProvider(
            api_key=api_key,
            base_url=base_url,
            model=model,
        )

    else:
        # OpenAI-compatible: OpenRouter, etc.
        api_key = os.environ.get("OPENROUTER_API_KEY") or os.environ.get("PICOC_API_KEY")
        if not api_key:
            print("Error: OPENROUTER_API_KEY or PICOC_API_KEY required for openai provider", file=sys.stderr)
            sys.exit(1)

        provider = OpenRouterProvider(
            api_key=api_key,
            base_url=os.environ.get("PICOC_BASE_URL"),
            model=os.environ.get("PICOC_MODEL"),
        )

    # Create agent and register tools
    agent = Agent(provider)
    agent.tools.register(ReadFileTool())
    agent.tools.register(WriteFileTool())
    agent.tools.register(ExecuteTool())

    # Run agent
    result = agent.run(args.message)
    print(result)


if __name__ == "__main__":
    main()
