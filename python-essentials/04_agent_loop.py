"""Run a small agent loop with one Python tool."""

import json
import os
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI


def add(a: int, b: int) -> int:
    return a + b


# FUNCTIONS maps tool names to Python code. TOOLS describes them to the model.
FUNCTIONS = {"add": add}
TOOLS = [
    {
        "type": "function",
        "name": "add",
        "description": "Add two integers.",
        "parameters": {
            "type": "object",
            "properties": {"a": {"type": "integer"}, "b": {"type": "integer"}},
            "required": ["a", "b"],
            "additionalProperties": False,
        },
        "strict": True,
    }
]


def main():
    load_dotenv(Path(__file__).resolve().parents[1] / ".env")
    if not os.getenv("OPENAI_API_KEY"):
        raise SystemExit("Set OPENAI_API_KEY in the repository root's .env file.")

    client = OpenAI(timeout=30)
    model = os.getenv("OPENAI_MODEL", "gpt-5.4-mini")
    history = [
        {"role": "user", "content": "Use the add tool twice to calculate (17 + 25) + 8."}
    ]

    for turn in range(5):
        # Require a tool on turn one. Let the model decide when to finish after that.
        response = client.responses.create(
            model=model,
            input=history,
            tools=TOOLS,
            tool_choice="required" if turn == 0 else "auto",
            parallel_tool_calls=False,
        )
        calls = [item for item in response.output if item.type == "function_call"]
        if not calls:
            print(response.output_text)
            return

        # Keep the tool requests and append a result for each call ID.
        history.extend(response.output)
        for call in calls:
            arguments = json.loads(call.arguments)
            result = FUNCTIONS[call.name](**arguments)
            print(f"{call.name} {arguments} -> {result}")
            history.append({
                "type": "function_call_output",
                "call_id": call.call_id,
                "output": str(result),
            })

    raise SystemExit("Stopped after five model turns.")


if __name__ == "__main__":
    main()
