import asyncio
import traceback


import httpx

from app.agent.orchestrator import run_agent

from app.agent.memory import ConversationState


async def main():

    async with httpx.AsyncClient(timeout=30) as client:

        response = await client.post(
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

    state = ConversationState()

    print("\nWelcome to Twiggy Genie!")
    print("Type 'exit' to stop.\n")

    while True:

        user_message = input("You: ").strip()

        if user_message.lower() == "exit":
            break

        if not user_message:
            continue

        try:

            result = await run_agent(
                user_message,
                token,
                state
            )

            print("\n--- Tool Trace ---")

            for call in result["tool_calls"]:

                print("Tool:", call["tool"])
                print("Arguments:", call["arguments"])
                print(
                    "Success:",
                    call["result"]["success"]
                )

            print("\nGenie:", result["reply"])
            print()

        except Exception as exc:
            print("\nError:", exc)
            traceback.print_exc()


if __name__ == "__main__":
    asyncio.run(main())
