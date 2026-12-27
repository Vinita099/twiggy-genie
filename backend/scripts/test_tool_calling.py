
import asyncio

from app.agent.llm import generate_response


async def main():

    messages = [
        {
            "role": "system",
            "content": (
                "You are Genie, a food delivery assistant. "
                "Use the available tool to search restaurants "
                "when the user requests food."
            )
        },
        {
            "role": "user",
            "content": (
                "Find spicy food under Rs. 300 "
                "that arrives within 30 minutes."
            )
        }
    ]

    tools = [
        {
            "type": "function",
            "function": {
                "name": "search_restaurants",
                "description": "Search for matching restaurants",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "max_price": {
                            "type": "integer"
                        },
                        "min_spice": {
                            "type": "integer",
                            "description": "Spice level from 1 to 5"
                        },
                        "max_eta": {
                            "type": "integer"
                        }
                    },
                    "required": [
                        "max_price",
                        "min_spice",
                        "max_eta"
                    ]
                }
            }
        }
    ]

    response = await generate_response(
        messages,
        tools
    )

    message = response.choices[0].message

    print("Model:", response.model)

    if message.tool_calls:

        for call in message.tool_calls:

            print("\nTool:", call.function.name)
            print("Arguments:", call.function.arguments)

        print("\nTool calling test passed!")

    else:

        print("No tool call generated")
        print(message.content)

    print("\nToken usage:", response.usage)


if __name__ == "__main__":
    asyncio.run(main())
