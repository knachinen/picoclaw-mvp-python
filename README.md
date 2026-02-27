# PicoClaw MVP

Ultra-tiny AI agent in Python using uv and OpenRouter.

## Features

- Receives messages from CLI
- Calls LLM (via OpenRouter - supports 500+ models)
- Executes tools: read_file, write_file, execute
- Returns responses

## Setup

```bash
# Set your OpenRouter API key
export OPENROUTER_API_KEY="sk-or-v1-..."

# Optional: set attribution headers
export OPENROUTER_SITE_URL="https://example.com"
export OPENROUTER_APP_NAME="PicoClaw"
```

Get an API key at [openrouter.ai](https://openrouter.ai)

## Usage

```bash
# Simple conversation
uv run python -m picoclaw -m "Hello, who are you?"

# File reading
uv run python -m picoclaw -m "Read README.md and summarize it"

# File writing
uv run python -m picoclaw -m "Create hello.txt with 'Hello World'"

# Command execution
uv run python -m picoclaw -m "List files in current directory"

# Multi-turn tool use
uv run python -m picoclaw -m "Create todo.txt with 'Task 1', then read it back"
```

## Project Structure

```
src/picoclaw/
├── __init__.py          # Package init
├── __main__.py          # Entry point for python -m
├── main.py              # CLI argument parsing
├── agent.py             # Core agent loop
├── provider.py          # LLM provider + OpenRouter
├── tools.py             # Tool framework
├── tools_filesystem.py  # read_file, write_file
└── tools_shell.py       # execute
```

## Model

Default: `anthropic/claude-3.5-sonnet`

Change in `provider.py` or make it configurable.

## License

MIT
