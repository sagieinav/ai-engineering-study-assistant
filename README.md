<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/media/cover-dark.png">
  <img alt="AI Study Assistant" src="docs/media/cover-dark.png" width="100%">
</picture>

# AI Engineering Study Assistant

An agentic study assistant in Python for managing courses, assignments, notes, and deadlines in natural language. Seven plain-Python tools are exposed over an **MCP v2** server (`streamable-http` and `stdio`) and consumed by a discovery client, a manual Anthropic tool-calling loop, a LangChain interactive chat agent, and Claude Desktop.
Backed by atomic JSON persistence, provider-agnostic model fallbacks, and pytest coverage.

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
```

Fill in at least one API key in `.env` (`ANTHROPIC_API_KEY`, `ANTHROPIC_API_KEY_FALLBACK`, or `OPENROUTER_API_KEY`) for `agent.py`. Note: `mcp_loop.py` and the Part 1 `local/manual_loop.py` call the Anthropic SDK directly and require `ANTHROPIC_API_KEY`.

> The committed `data/courses.json` and `data/assignments.json` files include sample records from the Part 1–2 runs. Replace their contents with `[]` if you want to start from an empty slate.

## How to Run

Run all commands from the repo root with the virtual environment active.

### Interactive Agent (`stdio` — default)

Spawns the MCP server automatically as a child process (no separate server terminal needed):

```bash
python src/clients/over_mcp/agent.py
```


### Over `streamable-http` (two terminals)

1. **Terminal 1 — start the MCP server** (`http://localhost:8001/mcp`):
   ```bash
   python src/server/mcp_server.py
   ```


2. **Terminal 2 — run any MCP client:**
   ```bash
   python src/clients/over_mcp/discover_tools.py   # list the 7 tools and their JSON schemas
   python src/clients/over_mcp/mcp_loop.py         # manual Anthropic tool-calling loop
   python src/clients/over_mcp/agent.py http       # LangChain interactive chat over HTTP
   ```

### Claude Desktop (`stdio`)

Add the server to `claude_desktop_config.json` (*Settings → Developer → Edit Config*) using the absolute paths to your `.venv` Python and `src/server/mcp_server.py`, then quit and relaunch Claude Desktop:

```json
{
  "mcpServers": {
    "courses": {
      "command": "/path/to/ai-engineering-study-assistant/.venv/bin/python",
      "args": ["/path/to/ai-engineering-study-assistant/src/server/mcp_server.py", "stdio"]
    }
  }
}
```

## Architecture & Project Structure

```text
Claude Desktop / agent.py / mcp_loop.py / discover_tools.py
                      │  MCP v2 (stdio or streamable-http)
                      ▼
            src/server/mcp_server.py
                      │
                      ▼
        src/tools.py ──▶ src/storage.py ──▶ data/*.json
```

```text
.
├── src/
│   ├── server/
│   │   └── mcp_server.py —> MCP v2 server (streamable-http default, or stdio)
│   ├── clients/
│   │   ├── over_mcp/
│   │   │   ├── discover_tools.py —> prints all 7 tools and their input_schema
│   │   │   ├── mcp_loop.py —> manual Anthropic tool-calling loop over MCP
│   │   │   └── agent.py —> LangChain interactive chat with history (stdio / http)
│   │   ├── local/ — Part 1 reference clients (direct tool imports)
│   │   └── prompts.py —> shared system prompt and test prompts
│   ├── tools.py —> 7 plain-Python tools registered in ALL_TOOLS
│   ├── storage.py —> atomic JSON load/save helpers
│   ├── config.py —> env settings, model fallbacks, and MCP URL
│   ├── constants.py —> project paths and data filenames
│   └── llm.py —> provider-agnostic chat model factory
├── data/ —> courses.json, assignments.json (and notes.json at runtime)
├── tests/ —> pytest suite for tools, MCP server, and LLM config
├── screenshots/ —> Stage 3 bug capture and Stage 5–6 verification screenshots
├── submission.pdf —> Part 1 report
└── submission2.pdf —> Part 2 report
```
