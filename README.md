<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/media/cover-dark.png">
  <img alt="AI Study Assistant" src="docs/media/cover-dark.png" width="100%">
</picture>

# AI Engineering Study Assistant
An agentic study assistant in Python for managing courses, assignments, and deadlines in natural language. Demonstrates both a from-scratch tool-calling loop and a LangChain agent with provider-agnostic model fallbacks, atomic JSON persistence, and unit-tested tool boundaries. The same tools are also served over MCP.

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
```

Fill in at least one API key in `.env`.

## How to Run

Run all commands from the repo root, with the virtual environment active.

### Part 1: Tools called directly

- **Tool check, no LLM** (writes a test course, assignment and note to `data/`):
  ```bash
  python src/tools.py
  ```
- **Manual tool-calling loop:**
  ```bash
  python src/clients/local/manual_loop.py
  ```
- **LangChain agent:**
  ```bash
  python src/clients/local/agent.py
  ```

### Part 2: Tools served over MCP

1. Start the server and leave it running (`http://localhost:8001/mcp`):
   ```bash
   python src/server/mcp_server.py
   ```
2. In a second terminal, list the tools it exposes:
   ```bash
   python src/clients/over_mcp/discover_tools.py
   ```

Restart the server after changing its code. To use `stdio` instead of HTTP, run `python src/server/mcp_server.py stdio`.

### Tests

```bash
pytest
```

## Project Structure

- `src/tools.py` — 7 course/assignment/note tools: plain Python functions, registered in `ALL_TOOLS`
- `src/storage.py` & `src/constants.py` — atomic JSON persistence under `data/`
- `src/config.py` & `src/llm.py` — environment settings and chat model factory with fallbacks
- `src/server/mcp_server.py` — MCP server exposing the 7 tools (`streamable-http` by default, or `stdio`)
- `src/clients/prompts.py` — system prompt and test prompts shared by the clients
- `src/clients/local/` — clients that import the tools directly: `manual_loop.py` (Anthropic) and `agent.py` (LangChain)
- `src/clients/over_mcp/` — clients that get the tools from the MCP server: `discover_tools.py`
- `data/` — `courses.json`, `assignments.json` (and `notes.json`, created at runtime)
- `tests/` — pytest suite for the tools, MCP server and LLM configuration
- `submission.pdf` — Part 1 submission report
