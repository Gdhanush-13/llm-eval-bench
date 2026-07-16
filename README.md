# 🧪 LLM Eval Bench

![CI](https://github.com/Gdhanush-13/llm-eval-bench/actions/workflows/ci.yml/badge.svg)
![Python](https://img.shields.io/badge/python-3.11-blue)
![License](https://img.shields.io/badge/license-MIT-blue)
![Docker](https://img.shields.io/badge/docker-ready-blue)

> **Automated LLM evaluation framework.** Benchmark prompts across models, detect hallucinations with LLM-as-judge, track quality metrics over time, and version your prompts — all via REST API with Langfuse observability.

---

## Architecture

```mermaid
flowchart TD
    A([👤 Engineer]) -->|POST /evals/run| B[FastAPI]
    B --> C[Eval Engine\nasyncio.gather]
    C --> D[Prompt Template + Dataset]
    D -->|Parallel inference| E1[OpenAI GPT-4o-mini]
    D -->|Parallel inference| E2[Anthropic Claude]
    E1 & E2 --> F[Raw Outputs]
    F --> G[Metrics Pipeline]
    G --> G1[Exact Match]
    G --> G2[Token F1]
    G --> G3[Sequence Similarity]
    F --> H{check_hallucination?}
    H -->|Yes| I[LLM-as-Judge\nGPT-4o-mini]
    I --> J[hallucination_detected\n+ confidence + reason]
    G1 & G2 & G3 & J --> M[(PostgreSQL\nEval Results)]
    M --> N[Langfuse\nObservability Traces]
    B -->|POST /prompts/| O[(Prompt Version\nRegistry)]
    B -->|POST /benchmarks/| P[(Benchmark\nDataset Store)]
    B -->|GET /dashboard/| Q([📊 Aggregated Dashboard\navg_f1, hallucination_rate, latency])
```

### How It Works

| Step | Component | Description |
|------|-----------|-------------|
| **Upload Dataset** | `POST /benchmarks/` | Named benchmark with `{input, expected_output}` pairs |
| **Version Prompts** | `POST /prompts/` | Auto-versioned prompt templates with tags |
| **Run Eval** | `POST /evals/run` | Concurrent inference → metrics → optional hallucination check |
| **Metrics** | `metrics.py` | Exact match, Token F1, Sequence Similarity |
| **Hallucination** | `hallucination.py` | LLM-as-judge pattern with confidence score + reason |
| **Observability** | Langfuse | All traces, scores, latencies sent to Langfuse dashboard |
| **Dashboard** | `GET /dashboard/` | Aggregated KPIs: avg F1, hallucination rate, top models |

---

## Project Structure

```
llm-eval-bench/
├── src/
│   ├── main.py                    # FastAPI app
│   ├── config.py                  # Pydantic settings
│   ├── core/
│   │   ├── evaluator.py           # Concurrent batch eval engine
│   │   ├── metrics.py             # Exact match, F1, similarity
│   │   └── hallucination.py       # LLM-as-judge detector
│   ├── api/routes/
│   │   ├── evals.py               # POST /evals/run
│   │   ├── prompts.py             # Prompt version registry
│   │   ├── benchmarks.py          # Dataset management
│   │   └── dashboard.py           # Aggregated metrics
│   └── db/session.py              # Async SQLAlchemy
├── tests/test_evals.py
├── docker-compose.yml
└── requirements.txt
```

---

## Quick Start

```bash
git clone https://github.com/Gdhanush-13/llm-eval-bench
cd llm-eval-bench
cp .env.example .env        # set OPENAI_API_KEY
docker-compose up -d
pip install -r requirements.txt
uvicorn src.main:app --reload
```

Swagger UI → `http://localhost:8002/docs`

---

## API Reference

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/api/v1/evals/run` | Run eval on a dataset |
| `POST` | `/api/v1/prompts/` | Create prompt version |
| `GET` | `/api/v1/prompts/{name}/latest` | Get latest prompt version |
| `POST` | `/api/v1/benchmarks/` | Upload benchmark dataset |
| `GET` | `/api/v1/dashboard/` | Aggregated metrics |

```bash
# Run an eval with hallucination detection
curl -X POST http://localhost:8002/api/v1/evals/run \
  -H "Content-Type: application/json" \
  -d '{
    "dataset": [{"input": "Capital of France?", "expected_output": "Paris"}],
    "prompt_template": "Answer concisely: {input}",
    "check_hallucination": true,
    "context": "France is a country in Western Europe. Its capital is Paris."
  }'
```

---

## Tech Stack

| Layer | Technology |
|-------|------------|
| API | FastAPI + Uvicorn |
| LLM | OpenAI GPT-4o-mini + Anthropic Claude |
| Metrics | Custom (Exact Match, Token F1, SeqSim) |
| Hallucination | LLM-as-judge (GPT-4o-mini) |
| Database | PostgreSQL (async SQLAlchemy) |
| Observability | Langfuse |
| CI/CD | GitHub Actions |

## Tests
```bash
pytest tests/ -v
```

## Roadmap
- [ ] RAGAS integration (faithfulness, answer relevance)
- [ ] Side-by-side model comparison UI
- [ ] Scheduled regression evals (cron)
- [ ] Anthropic Claude support in evaluator

## Related Projects
- [support-docs-copilot](https://github.com/Gdhanush-13/support-docs-copilot) — RAG assistant this evaluates
- [guardrails-ai](https://github.com/Gdhanush-13/guardrails-ai) — Safety layer
- [ai-release-pipeline](https://github.com/Gdhanush-13/ai-release-pipeline) — LLMOps + prompt registry
