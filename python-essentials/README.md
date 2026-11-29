# Python essentials

Complete the [setup checklist](SETUP.md), activate the shared `.venv`, and run the examples from the course repository root.

| Example | What it shows |
| --- | --- |
| [`01_files.py`](01_files.py) | Write and read a UTF-8 text file with `pathlib`. |
| [`02_tools.py`](02_tools.py) | Decode JSON arguments and call a Python function by name. |
| [`03_openai_call.py`](03_openai_call.py) | Send one prompt to the OpenAI Responses API and print the reply. |
| [`04_agent_loop.py`](04_agent_loop.py) | Let the model request an `add` function, run it in Python, and send back the result. |
| [`05_tiny_gpt.py`](05_tiny_gpt.py) | Train a small transformer to predict the next character, then generate text. |

## Run offline

```sh
python python-essentials/01_files.py
python python-essentials/02_tools.py
```

The first script prints the text it wrote to a temporary file. The second prints `42`.

## Run with OpenAI

If the repository root has no `.env`, copy [`.env.example`](../.env.example) to `.env`. Set `OPENAI_API_KEY` in that local file and keep it out of Git. Both scripts default to `gpt-5.4-mini`. You can set `OPENAI_MODEL` in `.env` to use another Responses API model with function calling. [OpenAI API quickstart](https://developers.openai.com/api/docs/quickstart) · [Model capabilities](https://developers.openai.com/api/docs/models/gpt-5.4-mini)

```sh
python python-essentials/03_openai_call.py
python python-essentials/04_agent_loop.py
```

The loop prints each tool call and its result before the final reply. Follow `history` to see what gets sent back to the model on the next turn. [OpenAI function calling guide](https://developers.openai.com/api/docs/guides/function-calling)

**Try it.** Add a `multiply` function to the loop, describe its inputs in `TOOLS`, register it in `FUNCTIONS`, and change the prompt to use it.

## Train a tiny GPT-style model

With `.venv` active, install PyTorch for your platform. [PyTorch installation guide](https://docs.pytorch.org/get-started/)

- On Apple silicon Macs, run `uv pip install torch`.
- On Linux or Windows, run `uv pip install torch --index-url https://download.pytorch.org/whl/cpu` for the CPU build.

Install NumPy for PyTorch’s NumPy support, then run the example.

```sh
uv pip install numpy
python python-essentials/05_tiny_gpt.py
```

The script trains one transformer block from scratch on two lines of text. At each position, the model predicts the next character using the text it has seen so far. It runs on a CPU, prints the training loss, and samples a continuation of `the `.
