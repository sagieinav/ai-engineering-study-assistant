import asyncio

from langchain.agents import create_agent
from langchain.mcp import MCPAdapter


from src.clients.prompts import AGENT_PROMPTS, SYSTEM_PROMPT
from src.config import MCP_URL
from src.llm import get_model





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
    async with MCPAdapter(MCP_URL) as adapter:
        tools = await adapter.list_tools()
        agent = create_agent(model=get_model(), tools=tools, system_prompt=SYSTEM_PROMPT)
        await chat_loop(agent)

if __name__ == "__main__":
    asyncio.run(main())