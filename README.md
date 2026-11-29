# Agentic AI course

- [Syllabus](syllabus.md)
- [Session 01 kickoff run sheet](session-01-kickoff/RUNSHEET.md)
- [X-ray demo](xray-demo/README.md) from the earlier class

## Python setup

From the repository root, use `uv` to create the shared Python 3.13 virtual environment and install the demo dependencies.

```sh
uv venv --python 3.13 .venv
uv pip install --python .venv/bin/python -r xray-demo/requirements.txt
source .venv/bin/activate
```

For the X-ray demo, continue in `xray-demo/` and follow its setup instructions. Keep real credentials in local `.env` files and use placeholders in any `.env.example` files you share.
