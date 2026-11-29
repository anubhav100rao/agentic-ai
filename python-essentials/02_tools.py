"""Turn a tool name and JSON arguments into a Python function call."""

import json


def add(a: int, b: int) -> int:
    return a + b


functions = {"add": add}
tool_call = {"name": "add", "arguments": '{"a": 17, "b": 25}'}

arguments = json.loads(tool_call["arguments"])
result = functions[tool_call["name"]](**arguments)
print(result)
