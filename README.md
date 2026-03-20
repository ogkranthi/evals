# Microsoft Foundry Evaluations — Demo Project

Hands-on demos for the Microsoft Foundry evaluation stack, structured in four tiers so you can start with zero configuration and progressively unlock more capabilities.

## Evaluator Tiers

| Tier | What | Infra Needed | Demos |
|------|------|-------------|-------|
| **1 — Local NLP** | String/token overlap metrics (F1, BLEU, ROUGE, METEOR) | None | `demo1`, notebooks 01-02 |
| **2 — AI-Assisted** | LLM-as-judge quality metrics (Coherence, Fluency, Groundedness, …) | Azure OpenAI **or** OpenAI API key | `demo2`, notebook 03 |
| **3 — Safety** | Content safety evaluators (Violence, Sexual, SelfHarm, …) | Microsoft Foundry project | `demo5`, notebook 06 |
| **4 — Cloud Batch** | Remote evaluation runs at scale | Foundry project + `azure-ai-projects` | `demo6`, notebook 06 |
| **5 — Red Teaming** | Automated adversarial testing of AI apps | Foundry project + `[redteam]` extra | `demo7`, notebook 07 |

Custom evaluators (code-based and prompt-based) are covered in `demo3` / notebook 04.
The end-to-end pipeline with `evaluate()` is covered in `demo4` / notebook 05.

## Quick Start

```bash
# 1. Clone and install
pip install -r requirements.txt

# 2. Run the first demo (zero config needed)
python scripts/demo1_local_nlp_evaluators.py

# 3. For AI-assisted evaluators, copy and configure .env
cp .env.example .env
# Edit .env with your Azure OpenAI or OpenAI credentials
python scripts/demo2_ai_assisted_evaluators.py
```

## Project Layout

```
├── data/                    Sample datasets (JSONL)
├── src/
│   ├── config.py            Central configuration loader
│   ├── custom_evaluators/   Code-based and prompt-based custom evaluators
│   └── utils/               Data loading and result display helpers
├── scripts/                 Runnable Python demo scripts (demo1-demo7)
└── notebooks/               Interactive Jupyter notebooks (01-07)
```

## Prerequisites by Demo

| Demo | Python | `azure-ai-evaluation` | API Key | Foundry Project |
|------|--------|-----------------------|---------|-----------------|
| demo1 | 3.9+ | Yes | — | — |
| demo2 | 3.9+ | Yes | Yes | — |
| demo3 | 3.9+ | Yes | For prompt-based only | — |
| demo4 | 3.9+ | Yes | Yes | — |
| demo5 | 3.9+ | Yes | — | Yes |
| demo6 | 3.9+ | Yes + `azure-ai-projects` | — | Yes |
| demo7 | 3.10+ | Yes + `[redteam]` extra | — | Yes |

## Setup Guides

- **Tier 2 (API key):** Create an Azure OpenAI resource, deploy `gpt-4o-mini`, copy the endpoint + key into `.env`. Alternatively, use a standard OpenAI API key.
- **Tier 3 (Safety):** Create an Microsoft Foundry project, fill in subscription/resource-group/project-name in `.env`, and run `az login`.
- **Tier 4 (Cloud):** Same as Tier 3, plus set `AZURE_AI_PROJECT_ENDPOINT` in `.env`.
- **Tier 5 (Red Teaming):** Same as Tier 3, plus `pip install "azure-ai-evaluation[redteam]"`. Requires Python 3.10+.
