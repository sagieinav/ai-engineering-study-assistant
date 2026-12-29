import asyncio

from src.server.mcp_server import mcp
from src.tools import ALL_TOOLS


def test_server_exposes_all_tools_with_descriptions() -> None:
    tools = asyncio.run(mcp.list_tools())
    assert [t.name for t in tools] == [fn.__name__ for fn in ALL_TOOLS]
    assert len(tools) == 7
    assert all(t.description for t in tools)


def test_get_assignments_schema_comes_from_signature() -> None:
    tools = {t.name: t for t in asyncio.run(mcp.list_tools())}
    schema = tools["get_assignments"].input_schema
    assert schema["properties"]["course_name"]["type"] == "string"
    assert schema["required"] == ["course_name"]


def test_call_tool_returns_courses() -> None:
    result = asyncio.run(mcp.call_tool("get_courses", {}))
    assert not result.is_error
    text = "\n".join(b.text for b in result.content if b.type == "text")
    assert "DS" in text


def test_call_tool_unknown_course_returns_error_message() -> None:
    result = asyncio.run(mcp.call_tool("get_assignments", {"course_name": "Nope"}))
    assert not result.is_error
    text = "\n".join(b.text for b in result.content if b.type == "text")
    assert text.startswith("Error:")
