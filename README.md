# Enterprise Multi-Agent AI Knowledge Platform

Five specialized stages — Planner, Retriever, Reasoner, Verifier, Reporter — execute a bounded pipeline. Each request returns the plan, trace, evidence and citation-validation result. No autonomous external actions are performed.

## Quick start

Python 3.11+ recommended.

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn app:app --reload
```

Open http://127.0.0.1:8000/docs for the interactive OpenAPI interface.

### Try it

```bash
curl -X POST http://127.0.0.1:8000/documents -H "Content-Type: application/json" -d '{"name":"sample","text":"Critical outages are escalated immediately. Standard tickets are answered within two business days."}'
curl -X POST http://127.0.0.1:8000/ask -H "Content-Type: application/json" -d '{"question":"How are critical outages handled?"}'
curl -X POST "http://127.0.0.1:8000/documents/pdf?name=policy.pdf" -H "Content-Type: application/pdf" --data-binary @policy.pdf
```

The answer includes source text, chunk IDs, retrieval scores, mode and citation-ID validation. The offline mode extracts relevant sentences. It does not call an AI model. Set OPENAI_API_KEY and optionally OPENAI_MODEL and OPENAI_BASE_URL (OpenAI-compatible API) to enable LLM generation. No secret is stored in this repository. Data is sent to the selected provider only when LLM mode is configured; use trusted and approved documents.

## Architecture

- engine.py: chunking, storage, ranking and answer generation.
- app.py: FastAPI routes; text and PDF ingestion, question answering, listing/deleting documents.
- agents.py: separate planner, retriever, reasoner, verifier and reporter stages.
- test_engine.py: deterministic retrieval, no-evidence, citation and storage tests.
- example.txt: fictional support-policy sample.

## Run tests

```bash
python -m unittest -v
```

## Limitations

This is a runnable demonstration, not a production service. Retrieval uses lexical term vectors rather than learned dense embeddings. Citation-ID verification checks reference integrity, not factual entailment. Authentication, rate limits, multi-tenant isolation, vector databases, evaluation datasets and monitoring are next steps. Do not expose this unauthenticated API to the internet or ingest confidential data without appropriate safeguards.
