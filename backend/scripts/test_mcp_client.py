
import asyncio
import json

import httpx

from mcp import ClientSession
from mcp.client.streamable_http import streamablehttp_client


BASE_URL = "http://127.0.0.1:8000"


async def main():

    async with httpx.AsyncClient(timeout=30) as http:

        response = await http.post(
            f"{BASE_URL}/api/eval/token",
            json={
                "diet": "veg",
                "allergens": ["peanut"],
                "city": "Bengaluru",
                "budget": 500
            }
        )

        response.raise_for_status()

        token = response.json()["token"]

        print("Evaluation token generated")


    headers = {
        "Authorization": f"Bearer {token}"
    }


    async with streamablehttp_client(
        f"{BASE_URL}/mcp",
        headers=headers
    ) as (read, write, _):

        async with ClientSession(read, write) as session:

            await session.initialize()

            print("MCP connection established")

            tools = await session.list_tools()

            print(f"Available tools: {len(tools.tools)}")

            assert len(tools.tools) == 8

            for tool in tools.tools:
                print(f"- {tool.name}")


            result = await session.call_tool(
                "view_cart",
                arguments={}
            )

            assert not result.isError, str(result.content)

            print("\nCart result:")

            print(
                json.dumps(
                    result.model_dump(mode="json"),
                    indent=2
                )
            )

            print("\nMCP client test passed!")


if __name__ == "__main__":
    asyncio.run(main())
