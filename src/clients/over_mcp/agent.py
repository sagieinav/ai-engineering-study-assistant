import asyncio
from unittest import result

from langchain.agents import create_agent
from langchain.mcp import MCPAdapter
from langchain_core.messages import AIMessage, system


from src.clients.prompts import AGENT_PROMPTS, SYSTEM_PROMPT
from src.config import MCP_URL
from src.llm import get_model

async def run_request(agent, request: str) -> None:
    print(f"\n=== REQUEST: {request} ===")
    result = await agent.ainvoke({"messages": [{"role": "user", "content": request}]})

    round_no = 0

    for msg in result["messages"]:
        if isinstance(msg, AIMessage):
            round_no += 1
            stop_reason = (
                    msg.response_metadata.get("stop_reason")
                    or msg.response_metadata.get("finish_reason")
            )
            print(f"[round {round_no}] stop_reason: {stop_reason}")
            for tc in msg.tool_calls:
                print(f"  -> {tc['name']}({tc['args']})")

    print(result["messages"][-1].text)



async def main() -> None:
    async with MCPAdapter(MCP_URL) as adapter:
        tools = await adapter.list_tools()
        agent = create_agent(model=get_model(),tools=tools,system_prompt=SYSTEM_PROMPT)
        for prompt in AGENT_PROMPTS:
            await run_request(agent, prompt)

if __name__ == "__main__":
    asyncio.run(main())