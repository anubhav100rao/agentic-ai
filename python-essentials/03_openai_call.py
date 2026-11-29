"""Send one prompt to the OpenAI Responses API."""

import os
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI


def main():
    load_dotenv(Path(__file__).resolve().parents[1] / ".env")
    if not os.getenv("OPENAI_API_KEY"):
        raise SystemExit("Set OPENAI_API_KEY in the repository root's .env file.")

    client = OpenAI(timeout=30)
    response = client.responses.create(
        model=os.getenv("OPENAI_MODEL", "gpt-5.4-mini"),
        input="Explain a Python virtual environment in one sentence.",
    )
    print(response.output_text)


if __name__ == "__main__":
    main()
