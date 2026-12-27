
import asyncio
import json

import httpx

from app.agent.mcp_client import (
    connect_mcp,
    get_llm_tools,
    execute_tool
)


async def main():

    async with httpx.AsyncClient(timeout=30) as http:

        response = await http.post(
            "http://127.0.0.1:8000/api/eval/token",
            json={
                "diet": "veg",
                "allergens": ["peanut"],
                "city": "Bengaluru",
                "budget": 500
            }
        )

        response.raise_for_status()

        token = response.json()["token"]


    async with connect_mcp(token) as session:

        print("Genie connected to MCP server")

        tools = await get_llm_tools(session)

        assert len(tools) == 8

        print("\nTools available to LLM:")

        for tool in tools:
            print(tool["function"]["name"])


        result = await execute_tool(
            session,
            "view_cart",
            {}
        )

        assert result["success"], result

        print("\nTool execution result:")

        print(json.dumps(result, indent=2))

        print("\nGenie MCP connection test passed!")


if __name__ == "__main__":
    asyncio.run(main())
