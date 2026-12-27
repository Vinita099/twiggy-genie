
import asyncio
import httpx


BASE_URL = "http://127.0.0.1:8000"


async def main():

    async with httpx.AsyncClient(timeout=120) as client:

        # Generate evaluation token

        response = await client.post(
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

        print("Authentication successful!\n")

        # Connect to streaming endpoint

        async with client.stream(
            "POST",
            f"{BASE_URL}/api/genie/chat/stream",
            headers={
                "Authorization": f"Bearer {token}"
            },
            json={
                "message": (
                    "Add one Kadai Paneer with "
                    "dish ID D0618 to my cart."
                ),
                "conversation_id": None
            }
        ) as response:

            response.raise_for_status()

            print("Streaming connection established!\n")

            async for line in response.aiter_lines():

                print(line, flush=True)


if __name__ == "__main__":
    asyncio.run(main())
