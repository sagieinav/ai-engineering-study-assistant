import asyncio

from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client
from mcp.types import Tool

from src.config import MCP_URL

def print_available_mcp_tools(tools: list[Tool]) -> None:
    print(f"Discovered {len(tools)} tools:\n")
    for tool in tools:
        print("----------")
        print(f"name: {tool.name}")
        print(f"description: {tool.description}")
        print(f"schema: {tool.inputSchema}")

async def discover_mcp_tools() -> None:
    async with streamable_http_client(MCP_URL) as (r, w, _):
        async with ClientSession(r, w) as session:
            await session.initialize()
            tools = (await session.list_tools()).tools
            print_available_mcp_tools(tools)


if __name__ == "__main__":
    asyncio.run(discover_mcp_tools())
