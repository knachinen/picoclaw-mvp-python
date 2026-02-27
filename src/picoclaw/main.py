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

    # Check for API key
    if not os.environ.get("OPENROUTER_API_KEY"):
        print("Error: OPENROUTER_API_KEY environment variable required", file=sys.stderr)
        sys.exit(1)

    # Import here to allow early arg parsing even if imports fail
    from picoclaw.provider import OpenRouterProvider
    from picoclaw.agent import Agent
    from picoclaw.tools_filesystem import ReadFileTool, WriteFileTool
    from picoclaw.tools_shell import ExecuteTool

    # Create provider
    provider = OpenRouterProvider()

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
