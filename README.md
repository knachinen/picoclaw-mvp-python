# PicoClaw MVP

Ultra-tiny AI agent in Python using uv and OpenRouter (or any OpenAI-compatible API).

## Features

- Receives messages from CLI
- Calls LLM (OpenRouter, Kimi Code, or any OpenAI-compatible API)
- Executes tools: read_file, write_file, execute
- Returns responses

## Setup

### Option 1: OpenRouter (Default)

```bash
export OPENROUTER_API_KEY="sk-or-v1-..."
# Optional: set attribution headers
export OPENROUTER_SITE_URL="https://example.com"
export OPENROUTER_APP_NAME="PicoClaw"
```

### Option 2: Kimi Code (Anthropic-compatible)

Kimi Code uses Anthropic-compatible API (like Claude Code):

```bash
export PICOC_PROVIDER="kimi"  # or "kimi-code" or "anthropic"
export ANTHROPIC_API_KEY="your-kimi-code-api-key"
# Base URL and model auto-configured for kimi, or set explicitly:
# export PICOC_BASE_URL="https://api.kimi.com/coding"
# export PICOC_MODEL="kimi-for-coding"
```

### Option 3: Other Providers

```bash
export PICOC_API_KEY="your-api-key"
export PICOC_BASE_URL="https://api.provider.com/v1"
export PICOC_MODEL="model-name"
```

## Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `PICOC_PROVIDER` | Provider: `openrouter`, `kimi`, `kimi-code`, `anthropic`, `openai` | `openrouter` |
| `OPENROUTER_API_KEY` | OpenRouter API key | - |
| `ANTHROPIC_API_KEY` | Anthropic/Kimi Code API key | - |
| `PICOC_API_KEY` | Generic fallback API key | - |
| `PICOC_BASE_URL` | Custom API base URL | Provider-specific |
| `PICOC_MODEL` | Model name | Provider-specific |
| `OPENROUTER_SITE_URL` | Site URL for OpenRouter | `https://example.com` |
| `OPENROUTER_APP_NAME` | App name for OpenRouter | `PicoClaw` |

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

## Configuration

Set environment variables in `.env` file or export them:

```bash
# .env file with both providers configured
OPENROUTER_API_KEY=sk-or-v1-your-openrouter-key
ANTHROPIC_API_KEY=your-kimi-code-key

# Default to OpenRouter
PICOC_PROVIDER=openrouter

# Switch to Kimi: PICOC_PROVIDER=kimi
```

Or switch at runtime:
```bash
# Use OpenRouter (default)
uv run python -m picoclaw -m "Hello"

# Use Kimi Code
PICOC_PROVIDER=kimi uv run python -m picoclaw -m "Hello"
```

## Providers Tested

- OpenRouter (default)
- Kimi Code
- Any OpenAI-compatible API

## License

MIT
