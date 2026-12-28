import asyncio

import sys
from pathlib import Path

from langchain.agents import create_agent
from langchain.mcp import MCPAdapter

from src.clients.prompts import  SYSTEM_PROMPT
from src.llm import get_model

PROJECT_ROOT = Path(__file__).resolve().parents[3]
SERVER_SCRIPT = PROJECT_ROOT / "src" / "server" / "mcp_server.py"


STDIO_CONFIG = {
    "mcpServers": {
        "courses": {
            "command":sys.executable,
            "args": [str(SERVER_SCRIPT), "stdio"],
            }
        }
    }

async def chat_loop(agent) -> None:
    messages = []
    while True:
        user_input = input("\nYou: ").strip()
        if not user_input or user_input.lower() == "exit":
            break
        messages.append({"role": "user", "content": user_input})
        print(f"[sending {len(messages)} messages to agent]")

        result = await agent.ainvoke({"messages": messages})
        messages = result["messages"]

        print(result["messages"][-1].text)


async def main() -> None:
    async with MCPAdapter(STDIO_CONFIG) as adapter:
        tools = await adapter.list_tools()
        agent = create_agent(model=get_model(), tools=tools, system_prompt=SYSTEM_PROMPT)
        await chat_loop(agent)

if __name__ == "__main__":
    asyncio.run(main())