<h1 align="center">SOC Multiagent</h1>

Automated multi-agent security alert triage system. It takes an IOC
(IP, URL or hash) and returns a complete analysis: whether the alert is a real threat,
and an actionable response plan, all delivered as an email report.

# Features

- **Automated triage** - classifies every alert as `True Positive`, `False Positive`,
  `True Negative` or `False Negative` by contrasting VirusTotal detections against
  wider web evidence.
- **Response plan** - proposes short-term containment measures (blocks, host isolation,
  credential revocation) and long-term hardening measures.
- **Email reporting** - sends the full incident report to the security team via Gmail.
- **Structured output** - every agent returns validated Pydantic models, so results are
  always parseable instead of free-form text.
- **REST API and web UI** - analyze via `POST /analyze` or from the Streamlit interface.
- **Evaluation suite** - measures the pipeline against a LangSmith dataset of known cases
  (legitimate domains vs. real URLhaus malware samples), with LLM-as-judge graders for
  faithfulness and trajectory matching.

## Tech stack

- **Orchestration** - LangGraph, LangChain
- **LLM** — Google Gemini 2.5 Flash
- **Threat intel** - VirusTotal (`vt-py`), Tavily Search
- **Notifications** - Gmail API (`langchain-google-community`)
- **API** - FastAPI, Uvicorn
- **Web UI** - Streamlit
- **Validation & config** - Pydantic, pydantic-settings
- **Tracing & evaluation** - LangSmith, `agentevals`
- **Deployment** - Docker, Docker Compose

# Getting started

## Requirements

- Python 3.12
- API keys for Gemini, Tavily, VirusTotal, Gmail OAuth and LangSmith
- Copy `env_example` to `.env` and fill in the values

## Run it

One command brings up the whole API, interactive OpenAPI docs included:

```bash
docker compose up --build
```

Prefer to run it natively while developing:

```bash
pip install -r requirements.txt
uvicorn api:app --app-dir src --reload    # REST API
streamlit run streamlit_app.py            # analyst-facing web UI
langgraph dev                             # step through the graph, node by node
```

## API

| Endpoint | What it does |
|---|---|
| `POST /analyze` | Triages an IOC end to end and emails the report |
| `GET /health` | Liveness probe |
| `GET /docs` | Interactive OpenAPI documentation |

## Evaluate it

The golden dataset lives in LangSmith and is mirrored in `evals/dataset.py`, so it is
reviewable in git and rebuildable from scratch:

```bash
python -m evals.dataset    # push the dataset to LangSmith
python -m evals.evaluar    # score the pipeline against it
```

Every run is graded on classification accuracy, tool-call trajectory, and LLM-as-judge
faithfulness of the verdict and the response plan against the collected evidence.
