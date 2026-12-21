"""Stage 2: manual tool-calling loop against Anthropic (3 read-only tools)."""
import json
import os

import anthropic

from config import KEY_NAMES, MAX_ROUNDS, MAX_TOKENS, MODEL
from tools import get_assignments, get_courses, get_today


def make_clients() -> list[anthropic.Anthropic]:
    """One Anthropic client per key found in .env, in priority order."""
    keys = [os.getenv(name) for name in KEY_NAMES]
    clients = [anthropic.Anthropic(api_key=k) for k in keys if k]
    if not clients:
        raise RuntimeError(f"No Anthropic API key in .env (looked for: {', '.join(KEY_NAMES)})")
    return clients


# Anthropic clients in priority order (lecturer's key, then fallback)
clients = make_clients()

# the menu: what the LLM may ask for (descriptions come from the docstrings)
TOOLS = [
    {
        "name": "get_today",
        "description": get_today.__doc__,
        "input_schema": {"type": "object", "properties": {}, "required": []},
    },
    {
        "name": "get_courses",
        "description": get_courses.__doc__,
        "input_schema": {"type": "object", "properties": {}, "required": []},
    },
    {
        "name": "get_assignments",
        "description": get_assignments.__doc__,
        "input_schema": {
            "type": "object",
            "properties": {
                "course_name": {
                    "type": "string",
                    "description": "Exact course name, as returned by get_courses",
                },
            },
            "required": ["course_name"],
        },
    },
]

# the kitchen: tool name -> real function
TOOL_MAP = {
    "get_today": get_today,
    "get_courses": get_courses,
    "get_assignments": get_assignments,
}


def ask_llm(**kwargs) -> anthropic.types.Message:
    """Call the LLM; if the current key is rejected, switch to the next one."""
    while True:
        try:
            return clients[0].messages.create(**kwargs)
        except anthropic.AuthenticationError:
            if len(clients) == 1:
                raise  # no keys left - show the real error
            print("key rejected, switching to fallback key")
            clients.pop(0)  # drop the dead key for the rest of the run


def run_tools(content: list) -> list[dict]:
    """Run every tool the LLM asked for; return one tool_result block per request."""
    results = []
    for block in content:
        if block.type != "tool_use":  # skip text blocks
            continue
        try:
            result = TOOL_MAP[block.name](**block.input)  # name -> function, run with LLM's args
            text, is_error = json.dumps(result, ensure_ascii=False), False
        except Exception as e:  # bad args, unknown tool, broken file...
            text, is_error = f"Error: {e}", True  # tell the LLM instead of crashing
        results.append({
            "type": "tool_result",
            "tool_use_id": block.id,  # links this result to its request
            "content": text,          # content must be a string
            "is_error": is_error,     # lets the LLM know the tool failed
        })
    return results


def final_text(content: list) -> str:
    """Join the LLM's text blocks into one clean string."""
    return "\n".join(block.text for block in content if block.type == "text")


def run(question: str) -> None:
    """Answer one question, printing stop_reason, tools and input tokens per round."""
    print(f"\n=== {question} ===")
    messages: list[dict] = [{"role": "user", "content": question}]
    total_tokens = 0

    # each pass = one round = one call to the LLM (capped by MAX_ROUNDS)
    for round_no in range(1, MAX_ROUNDS + 1):
        response = ask_llm(model=MODEL, max_tokens=MAX_TOKENS, tools=TOOLS, messages=messages)

        # per-round report: why it stopped, what it asked for, input size
        requested = [block.name for block in response.content if block.type == "tool_use"]
        print(f"[round {round_no}] stop_reason: {response.stop_reason}")
        print(f"tools: {requested}")
        print(f"input_tokens: {response.usage.input_tokens}")
        total_tokens += response.usage.input_tokens

        # no tool request -> the LLM is done
        if response.stop_reason != "tool_use":
            if response.stop_reason == "max_tokens":
                print("warning: answer was cut off - raise MAX_TOKENS")
            print(final_text(response.content))
            break

        # tool request -> save it, run the tools, send the results back
        messages.append({"role": "assistant", "content": response.content})
        messages.append({"role": "user", "content": run_tools(response.content)})
    else:
        # runs only if the loop ended WITHOUT break = the LLM never finished
        print(f"stopped: reached {MAX_ROUNDS} rounds without a final answer")

    print(f"total input tokens: {total_tokens}")


if __name__ == "__main__":
    run("Which courses am I taking?")
    run("How many assignments do I have in total, across all courses?")
