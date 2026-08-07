<h1 align="center">SOC Multiagent</h1>

Automated multi-agent security alert triage system. It takes an IOC
(IP, URL or hash) and returns a complete analysis: whether the alert is a real threat,
its severity, and an actionable response plan, all delivered as an email report.

# Features

- **Automated triage** - classifies every alert as `True Positive`, `False Positive`,
  `True Negative` or `False Negative` by contrasting VirusTotal detections against
  wider web evidence.
- **Severity scoring** - rates each alert from `low` to `critical`, with a written
  justification and references backing the verdict.
- **Response plan** - proposes short-term containment measures (blocks, host isolation,
  credential revocation) and long-term hardening measures.
- **Email reporting** - sends the full incident report to the security team via Gmail.
- **Structured output** - every agent returns validated Pydantic models, so results are
  always parseable instead of free-form text.
- **REST API and CLI** - analyze via `POST /analyze` or interactively from the terminal.
- **Evaluation suite** - measures the pipeline against a dataset of known cases
  (legitimate domains vs. real URLhaus malware samples).

## Tech stack

- **Orchestration** - LangGraph, LangChain
- **LLM** - Google Gemini 2.5 Flash
- **Threat intel** - VirusTotal (`vt-py`), Tavily Search
- **Notifications** - Gmail API (`langchain-google-community`)
- **API** - FastAPI, Uvicorn
- **Validation & config** - Pydantic, pydantic-settings
- **Evaluation** - DeepEval
- **Deployment** - Docker, Docker Compose

# Installation and commands

## Requirements

- Python 3.12 and API keys for Gemini, Tavily, VirusTotal and Gmail OAuth.
- Copy `env_example` to `.env` and fill in the values

## Commands
- pip install -r requirements.txt
- docker compose up --build
- http://localhost:8000/health
- http://localhost:8000/analyze
- http://localhost:8000/docs
