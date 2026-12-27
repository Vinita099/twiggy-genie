
import asyncio

from app.mcp_server.server import mcp
import app.mcp_server.tools


async def main():

    tools = await mcp.list_tools()

    print(f"Total MCP tools: {len(tools)}")

    for tool in tools:
        print(f"- {tool.name}")

    expected = {
        "search_restaurants",
        "get_menu",
        "add_to_cart",
        "view_cart",
        "preview_order",
        "place_order",
        "track_order",
        "cancel_order"
    }

    actual = {tool.name for tool in tools}

    assert actual == expected

    print("\nAll eight MCP tools registered successfully!")


if __name__ == "__main__":
    asyncio.run(main())
