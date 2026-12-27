import sys

from mcp.server.fastmcp import FastMCP

from src.config import MCP_HOST, MCP_PORT
from src.tools import ALL_TOOLS

mcp = FastMCP("StudyAssistant", host=MCP_HOST, port=MCP_PORT)

for fn in ALL_TOOLS:
    mcp.add_tool(fn) # replaces `@mcp.tool()` annotation

if __name__ == "__main__":
    transport = sys.argv[1] if len(sys.argv) > 1 else "streamable-http"
    mcp.run(transport=transport)
