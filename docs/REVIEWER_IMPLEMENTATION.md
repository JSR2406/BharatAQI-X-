# BharatAQI-X reviewer implementation

## Scope and architecture

React/Vite dashboard → bounded HTTP client → FastAPI backend → optional local CSV city snapshot or explicitly labeled examples → educational conditional response. No autonomous agent, tool, RAG index, graph, MCP or A2A integration is required for this transparent bounded prototype. Legacy ML/LLM source remains historical and requires independent review before use.

## Verified code gaps in the preceding draft

| Path | Previous behavior | Change |
|---|---|---|
| backend/app.py startup | Automatically unpickled an unreviewed model artifact | Does not deserialize any ML artifact or load hotspot outputs |
| backend/app.py /predict | Heuristic could appear as model output | 503 unavailable until a validated model/feature manifest exists |
| backend/app.py /forecast | Generated random noise or a fabricated default | 503 unavailable until a validated forecasting model and data window exist |
| backend/app.py /hotspots and /explain | Returned fabricated hotspot/SHAP defaults without provenance | 503 unavailable; React demonstration charts remain explicitly labeled |
| backend/app.py /analyze, agent/agent.py | Legacy provider chain could infer causes/predictions and silently fallback | Deterministic, labeled input summary only; provider path disabled |
| tests/test_assistant.py | Six initial offline tests only | Regression tests for legacy route failures, bounded analysis, and startup artifact isolation |
| .github/workflows/reviewer-verification.yml | No exact-head remote Actions results | Offline backend tests/compile plus locked frontend build and source tests, no deployment |

## Reproduce

Python 3.11: `python -m pip install -r backend/requirements-reviewer.txt`, then `python -m unittest discover -s tests -v`. Node 24: `cd frontend && npm ci --ignore-scripts --no-audit --no-fund && npm run test:entry && npm run build`. These use synthetic inputs only. Review the exact GitHub Actions run for results (this file makes no prospective pass claim).

## Release gates (not completed)

- Source rights, station identifiers, time zones, units, missing sensor intervals, timestamps, and official provenance before real data; current optional CSV is not verified live data.
- Training with a chronological split, geographic held-out cohort, fit-only preprocessing, baseline comparison, leakage checks, model/version/data manifests and independent evaluation before enabling forecasting. SHAP must explain the same validated model and inputs, never serve as causal proof.
- Approved vendor credentials, source-grounded question routing, calibrated abstention, privacy, tenancy and independent QA before enabling LLM/RAG; provider fallback may not invent facts.
- Legacy Streamlit and ML pipelines are outside this specific FastAPI/React checkpoint and are not claimed production-ready; no deployments or paid calls in the workflow.
- Browser/mobile integration, security and dependency review, resource limits, monitored production rollout and rollback remain release gates.
