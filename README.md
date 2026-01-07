# Asana RL Seed Data Generator

This repository generates a realistic SQLite dataset simulating an Asana workspace for a large B2B SaaS company. Use `python src/main.py` after installing dependencies.

Quickstart

1. Create a virtualenv and install requirements:

```bash
python -m venv .venv
source .venv/bin/activate  # or .venv\Scripts\activate on Windows
pip install -r requirements.txt
```

2. Copy `.env.example` to `.env` and edit parameters (user count, date range, etc.).

3. Run the generator:

```bash
python src/main.py
```

Output: `output/asana_simulation.sqlite`

Notes

- The code is modular under `src/generators` and `src/utils`.
- LLM-based enrichment is optional and disabled by default. See `prompts/` for example prompt templates.
