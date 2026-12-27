
import os

from pathlib import Path
from dotenv import load_dotenv
from groq import Groq


load_dotenv(
    Path(__file__).resolve().parents[1] / ".env"
)


api_key = os.getenv("GROQ_API_KEY")

if not api_key:
    raise RuntimeError("GROQ_API_KEY is missing")


client = Groq(api_key=api_key)


models = client.models.list()

print("Groq API connection successful!")

print("\nAvailable models:\n")

for model in models.data:
    print(model.id)
