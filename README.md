<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/media/cover-dark.png">
  <img alt="AI Study Assistant" src="docs/media/cover-dark.png" width="100%">
</picture>

# AI Engineering Study Assistant
An agentic study assistant in Python for managing courses, assignments, and deadlines in natural language. Demonstrates both a from-scratch tool-calling loop and a LangChain agent with provider-agnostic model fallbacks, atomic JSON persistence, and unit-tested tool boundaries.

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
```

Fill in at least one API key in `.env`.

## How to Run

- **Stage 1: Direct tool check:**
  ```bash
  python src/tools.py
  ```
- **Stage 2: Manual loop tool-calling:**
  ```bash
  python src/clients/manual_loop.py
  ```
- **Stage 3–6: LangChain agent:**
  ```bash
  python src/clients/agent.py
  ```


## Project Structure

- `src/tools.py` — 7 course/assignment/note tools (`@tool`-decorated)
- `src/storage.py` & `src/constants.py` — atomic JSON persistence under `data/`
- `src/config.py` & `src/llm.py` — environment settings and chat model factory with fallbacks
- `src/clients/manual_loop.py` — Stage 2 manual Anthropic tool-calling loop
- `src/clients/agent.py` — Stage 3–6 LangChain agent runner
- `data/` — `courses.json`, `assignments.json` (and `notes.json`, created at runtime)
- `tests/` — pytest suite for tools and LLM configuration
- `submission.pdf` — Part 1 submission report
