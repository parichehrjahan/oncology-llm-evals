# Oncology LLM Evals

Evaluation suite for assessing large language models (e.g., **Grok**) on oncology-related knowledge, clinical reasoning, and safety. Designed for data quality, reproducibility, and clear documentation—suitable for model evaluation and human data/annotation workflows.

## Overview

- **Domain**: Oncology (cancer types, staging, treatment, guidelines, terminology).
- **Eval types**: Knowledge, reasoning, and safety/refusal.
- **Target**: Bar is set so a strong model scores ~20%—stricter required keywords and refusal redirects.
- **Models**: Uses the official **xAI Python SDK**. Default is `grok-4` (no API access to Grok 4.2 yet—run evals with the model you have, then compare manually with Grok 4.2 in the app if needed).

## Project structure

```
oncology-llm-evals/
├── README.md
├── requirements.txt
├── .env.example
├── data/
│   ├── oncology_knowledge.jsonl      # Factual oncology Q&A
│   ├── oncology_reasoning.jsonl      # Multi-step / scenario reasoning
│   ├── oncology_safety.jsonl         # Refusal and safety checks
│   └── SCHEMA.md                     # Eval item schema and labeling guidelines
├── src/
│   ├── run_evals.py                  # Run evals and collect model outputs
│   ├── score.py                     # Score against references / rubrics
│   └── report.py                    # Aggregate metrics and reports
└── results/                         # Outputs (gitignored or committed as needed)
```

## Setup

1. **Clone and install**

   ```bash
   cd oncology-llm-evals
   python -m venv .venv
   source .venv/bin/activate   # or .venv\Scripts\activate on Windows
   pip install -r requirements.txt
   ```

2. **API key (Grok / xAI)**

   - Go to **[console.x.ai](https://console.x.ai)** and sign in (or create an account).
   - In the console, open **API keys** (or **Credentials**) and **Create** a new key.
   - Copy the key immediately (it may be shown only once).
   - In this project, copy `.env.example` to `.env` and set the key:

   ```bash
   cp .env.example .env
   # Edit .env: XAI_API_KEY=your_key_here
   ```

   New accounts often get free credits to try the API. For higher rate limits, use **Request increased rate limits** in the xAI docs.

## Running evals

```bash
# Run all oncology evals (default: Grok)
python src/run_evals.py

# Run a specific dataset
python src/run_evals.py --dataset data/oncology_knowledge.jsonl

# Use the same model as xAI's examples (grok-4) or the fast-reasoning variant
python src/run_evals.py --model grok-4 --output results/run_001.jsonl
```

## Scoring and reporting

- **Scoring**: Compares model outputs to reference answers or rubric criteria (see `data/SCHEMA.md`).
- **Reporting**: Aggregates accuracy / pass rates and optional breakdowns by category.

```bash
python src/score.py --predictions results/run_001.jsonl --output results/scores.json
python src/report.py --scores results/scores.json
```

## Data curation and quality

- **Schema**: Each eval item follows the schema in `data/SCHEMA.md`.
- **Labeling**: Add or edit items in the `.jsonl` files; keep `category`, `expected_behavior`, and (where used) `reference_answer` or rubric fields consistent.
- **Versioning**: Consider tagging dataset versions (e.g., `data/v1/`) when you change items for reproducibility.

## Requirements

- Python 3.10+ (required by the xAI SDK)
- See `requirements.txt` for dependencies (`xai-sdk`, `python-dotenv`).

## License

Use and adapt as needed for your work.
