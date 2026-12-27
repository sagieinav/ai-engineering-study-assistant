import asyncio
import json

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
        print(f"input schema: {json.dumps(tool.input_schema, indent=2)}")
        print(f"output schema: {json.dumps(tool.output_schema, indent=2)}")

async def discover_mcp_tools() -> list[Tool]:
    async with streamable_http_client(MCP_URL) as (r, w):
        async with ClientSession(r, w) as session:
            await session.initialize()
            return (await session.list_tools()).tools

async def main() -> None:
    tools = await discover_mcp_tools()
    print_available_mcp_tools(tools)


if __name__ == "__main__":
    asyncio.run(main())
