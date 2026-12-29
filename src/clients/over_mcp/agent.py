import asyncio

import sys

from langchain.agents import create_agent
from langchain.mcp import MCPAdapter
from langchain_core.messages import AIMessage


from src.config import MCP_URL, MCP_STDIO_CONFIG
from src.clients.prompts import SYSTEM_PROMPT
from src.llm import get_model


async def chat_loop(agent) -> None:
    messages = []
    while True:
        try:
            user_input = input("\nYou: ").strip()
        except (KeyboardInterrupt, EOFError):
            break
        if not user_input:
            continue
        if user_input.lower() == "exit":
            break
        messages.append({"role": "user", "content": user_input})
        print(f"[sending {len(messages)} messages to agent]")

        prev_len = len(messages)
        result = await agent.ainvoke({"messages": messages})
        for msg in result["messages"][prev_len:]:
            if isinstance(msg, AIMessage):
                for tc in msg.tool_calls:
                    print(f"  -> {tc['name']}({tc['args']})")
        messages = result["messages"]

        print(result["messages"][-1].text)


async def main() -> None:
    transport = sys.argv[1] if len(sys.argv) > 1 else "stdio"
    if transport == "stdio":
        target = MCP_STDIO_CONFIG
    elif transport in ("http", "streamable-http"):
        target = MCP_URL
    else:
        sys.exit(f"Usage: python {sys.argv[0]} [stdio|http|streamable-http]")
    async with MCPAdapter(target) as adapter:
        tools = await adapter.list_tools()
        agent = create_agent(model=get_model(), tools=tools, system_prompt=SYSTEM_PROMPT)
        await chat_loop(agent)

if __name__ == "__main__":
    asyncio.run(main())
