# Before class

Please install Python 3.13, `uv`, and Docker with Compose. Then install the course libraries in the shared `.venv` and run the checks below.

## Python and libraries

1. Install `uv` using the instructions for your operating system. [uv installation guide](https://docs.astral.sh/uv/getting-started/installation/)
2. Install Python 3.13 and create the virtual environment. Run these commands from the course repository root. If `.venv` already uses Python 3.13, go directly to activation. [Managing Python with uv](https://docs.astral.sh/uv/guides/install-python/)

   ```sh
   uv python install 3.13
   uv venv --python 3.13 .venv
   ```

3. Activate `.venv` for your shell.

   | Shell | Command |
   | --- | --- |
   | macOS or Linux | `source .venv/bin/activate` |
   | Windows PowerShell | `.\.venv\Scripts\Activate.ps1` |

4. Install the libraries and check that Python and pytest are available.

   ```sh
   uv pip install -r python-essentials/requirements.txt
   python --version
   python -m pytest --version
   ```

The starter libraries cover OpenAI calls, local `.env` settings, tests, and the FastAPI service in Module 01. Install PyTorch when you reach the [tiny GPT exercise](README.md#train-a-tiny-gpt-style-model). The later modules will provide their own setup instructions for Hugging Face, LangGraph, PostgreSQL, MCP, and Stripe.

## Docker

Install and start Docker Desktop on macOS or Windows. On Linux, install and start Docker Engine with the Compose plugin. We'll use containers for services such as PostgreSQL. [Docker Desktop](https://docs.docker.com/get-docker/) · [Docker Engine](https://docs.docker.com/engine/install/) · [Compose plugin](https://docs.docker.com/compose/install/linux/)

```sh
docker compose version
docker run --rm hello-world
```

When the checks pass, start with the [Python examples](README.md).
