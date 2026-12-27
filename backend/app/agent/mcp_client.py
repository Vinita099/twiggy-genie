
import os
import json

from contextlib import asynccontextmanager

from mcp import ClientSession
from mcp.client.streamable_http import (
    streamablehttp_client
)


MCP_SERVER_URL = os.getenv(
    "MCP_SERVER_URL",
    "http://127.0.0.1:8000/mcp"
)


@asynccontextmanager
async def connect_mcp(token: str):

    headers = {
        "Authorization": f"Bearer {token}"
    }

    async with streamablehttp_client(
        MCP_SERVER_URL,
        headers=headers
    ) as (read, write, _):

        async with ClientSession(
            read, write
        ) as session:

            await session.initialize()

            yield session


async def get_llm_tools(session):

    response = await session.list_tools()

    tools = []

    for tool in response.tools:

        tools.append({
            "type": "function",
            "function": {
                "name": tool.name,
                "description": tool.description or "",
                "parameters": tool.inputSchema
            }
        })

    return tools


async def execute_tool(
    session,
    tool_name: str,
    arguments: dict
):

    result = await session.call_tool(
        tool_name,
        arguments=arguments
    )

    if result.isError:

        return {
            "success": False,
            "error": [
                item.text
                for item in result.content
                if item.type == "text"
            ]
        }

    if result.structuredContent is not None:

        return {
            "success": True,
            "data": result.structuredContent
        }

    texts = [
        item.text
        for item in result.content
        if item.type == "text"
    ]

    if len(texts) == 1:

        try:
            data = json.loads(texts[0])

        except json.JSONDecodeError:
            data = texts[0]

    else:
        data = texts

    return {
        "success": True,
        "data": data
    }
