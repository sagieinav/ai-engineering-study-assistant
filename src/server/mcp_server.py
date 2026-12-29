import sys

from mcp.server import MCPServer

from src.config import MCP_HOST, MCP_PORT
from src.tools import ALL_TOOLS

mcp = MCPServer("StudyAssistant")

for fn in ALL_TOOLS:
    mcp.add_tool(fn) # replaces `@mcp.tool()` annotation


if __name__ == "__main__":
    transport = sys.argv[1] if len(sys.argv) > 1 else "streamable-http"
    if transport == "stdio":
        mcp.run(transport="stdio")
    elif transport in ("http", "streamable-http"):
        mcp.run(transport="streamable-http", host=MCP_HOST, port=MCP_PORT)
    else:
        sys.exit(f"Usage: python {sys.argv[0]} [streamable-http|http|stdio]")
