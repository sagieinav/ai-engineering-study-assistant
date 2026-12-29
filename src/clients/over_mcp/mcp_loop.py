"""Stage 3: manual MCP tool-calling loop against Anthropic."""

import asyncio

import anthropic

from mcp import ClientSession, Tool
from mcp.client.streamable_http import streamable_http_client

from src.clients.prompts import MCP_LOOP_PROMPTS
from src.config import MAX_ROUNDS, MAX_TOKENS, MCP_URL, MODELS


def to_anthropic_tools(tools: list[Tool]) -> list[dict]:
    return [
        {
            "name": tool.name,
            "description": tool.description or "",
            "input_schema": tool.input_schema
        }
        for tool in tools
    ]


async def run_mcp_tool(session: ClientSession, block: anthropic.types.ToolUseBlock) -> dict:
    result = await session.call_tool(block.name, block.input)
    print(f"tool: {block.name} | args: {block.input}")
    print(f"raw result.content: {result.content}")
    parts = [b.text for b in result.content if b.type == "text"]
    return {
        "type": "tool_result",
        "tool_use_id": block.id,
        "content": "\n".join(parts) or "No results found.",
        "is_error": result.is_error,
    }


async def run_prompt(
    question: str,
    session: ClientSession,
    tools: list[dict],
    client: anthropic.Anthropic | None = None
) -> None:
    """Run the manual tool-calling loop for one user question."""
    client = client or anthropic.Anthropic()
    messages: list[dict] = [{"role": "user", "content": question}]
    total_tokens = 0

    print(f"\n=== QUESTION: {question} ===")

    for round_no in range(1, MAX_ROUNDS + 1):
        response = client.messages.create(
            model=MODELS["sonnet"],
            max_tokens=MAX_TOKENS,
            tools=tools,
            messages=messages,
        )

        tool_calls = [b for b in response.content if b.type == "tool_use"]
        tokens = response.usage.input_tokens
        total_tokens += tokens

        print(f"--- [round {round_no}] --- | stop_reason: {response.stop_reason} | input_tokens: {tokens}")

        # No more tool calls -> model gave us the final answer
        if response.stop_reason != "tool_use":
            if response.stop_reason == "max_tokens":
                print("warning: answer was cut off - raise MAX_TOKENS")
            answer = "\n".join(b.text for b in response.content if b.type == "text")
            print(f"Model's answer:\n{answer}")
            break

        # Append model's request and our tool results, then loop for the next round
        messages.append({"role": "assistant", "content": response.content})
        messages.append({"role": "user", "content": [await run_mcp_tool(session, b) for b in tool_calls]})
    else:
        print(f"stopped: reached {MAX_ROUNDS} rounds without a final answer")

    print(f"\ntotal input tokens: {total_tokens}")


async def main() -> None:
    async with streamable_http_client(MCP_URL) as (r, w):
        async with ClientSession(r, w) as session:
            await session.initialize()
            tools_mcp = (await session.list_tools()).tools
            tools_anthropic = to_anthropic_tools(tools_mcp)
            api_client = anthropic.Anthropic()
            for prompt in MCP_LOOP_PROMPTS:
                await run_prompt(prompt, session, tools_anthropic, api_client)


if __name__ == "__main__":
    asyncio.run(main())

