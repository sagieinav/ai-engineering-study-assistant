"""Stage 2: manual tool-calling loop against Anthropic (3 read-only tools)."""
import json

import anthropic

from src.config import MAX_ROUNDS, MAX_TOKENS, MODELS
from src.tools import get_assignments, get_courses, get_today

# Tool schemas: what we send to the LLM so it knows what tools exist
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

# Tool dispatch table: maps the tool name the LLM asks for -> our Python function
TOOL_MAP = {
    "get_today": get_today,
    "get_courses": get_courses,
    "get_assignments": get_assignments,
}


def run_tool(block: anthropic.types.ToolUseBlock) -> dict:
    """Execute one tool_use block and format it as an Anthropic tool_result dict."""
    try:
        result = TOOL_MAP[block.name](**block.input)
        is_error = isinstance(result, str) and result.startswith("Error:")
        content = result if isinstance(result, str) else json.dumps(result, ensure_ascii=False)
    except Exception as e:
        content, is_error = f"Error: {e}", True

    return {
        "type": "tool_result",
        "tool_use_id": block.id,
        "content": content,
        "is_error": is_error,
    }


def run(question: str, client: anthropic.Anthropic | None = None) -> None:
    """Run the manual tool-calling loop for one user question."""
    client = client or anthropic.Anthropic()
    messages: list[dict] = [{"role": "user", "content": question}]
    total_tokens = 0

    print(f"\n=== QUESTION: {question} ===")

    for round_no in range(1, MAX_ROUNDS + 1):
        response = client.messages.create(
            model=MODELS["sonnet"],
            max_tokens=MAX_TOKENS,
            tools=TOOLS,
            messages=messages,
        )

        tool_calls = [b for b in response.content if b.type == "tool_use"]
        tokens = response.usage.input_tokens
        total_tokens += tokens

        print(f"[round {round_no}] stop_reason: {response.stop_reason}")
        print(f"tools: {[b.name for b in tool_calls]}")
        print(f"input_tokens: {tokens}")

        # No more tool calls -> model gave us the final answer
        if response.stop_reason != "tool_use":
            if response.stop_reason == "max_tokens":
                print("warning: answer was cut off - raise MAX_TOKENS")
            answer = "\n".join(b.text for b in response.content if b.type == "text")
            print(answer)
            break

        print("---")

        # Append model's request and our tool results, then loop for the next round
        messages.append({"role": "assistant", "content": response.content})
        messages.append({"role": "user", "content": [run_tool(b) for b in tool_calls]})
    else:
        print(f"stopped: reached {MAX_ROUNDS} rounds without a final answer")

    print(f"total input tokens: {total_tokens}")


if __name__ == "__main__":
    api_client = anthropic.Anthropic()
    run("Which courses am I taking?", api_client)
    run("How many assignments do I have in total, across all courses?", api_client)
