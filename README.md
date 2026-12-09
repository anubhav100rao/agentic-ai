# Agentic AI course

- [Syllabus](syllabus.md)
- [Detailed curriculum](curriculum.md): 24 classes, simulations, assessment
- [Class 3: working with coding agents](session-03-coding-agents/STUDENT.md)
- [Class 4: embeddings and semantic search](session-04-embeddings/STUDENT.md) ([run sheet](session-04-embeddings/RUNSHEET.md), [demo](session-04-embeddings/demo/README.md))
- [Session 01 kickoff run sheet](session-01-kickoff/RUNSHEET.md)
- [Python essentials](python-essentials/README.md)
- [X-ray demo](xray-demo/README.md) from the earlier class

## Python setup

Follow the [setup checklist](python-essentials/SETUP.md) to install Python 3.13, Docker, and the starter libraries. It includes the steps to create and activate the shared `.venv`.

For the X-ray demo, install its dependencies from the repository root with `.venv` active.

```sh
uv pip install -r xray-demo/requirements.txt
```

For the X-ray demo, continue in `xray-demo/` and follow its setup instructions. Keep real credentials in local `.env` files and use placeholders in any `.env.example` files you share.
