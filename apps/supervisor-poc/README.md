# Supervisor Agent POC (external app)

Small FastAPI service that runs a multi-agent supervisor loop and exposes HTTP
endpoints for n8n to schedule runs, accept feedback, and retrieve status.

## Quick start

```bash
cd apps/supervisor-poc
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

## Endpoints

- `POST /run-cycle` - run a supervisor cycle
- `POST /feedback` - accept course corrections
- `GET /status` - latest run summary
- `GET /health` - readiness probe

## Environment variables

- `SUPERVISOR_POC_OLLAMA_URL` (default: `http://localhost:11434`)
- `SUPERVISOR_POC_MODEL` (default: `llama3.2`)
- `SUPERVISOR_POC_LLM_DISABLED` (default: `false`)
- `SUPERVISOR_POC_DATA_DIR` (default: `<repo>/shared/supervisor-poc`)

## Notes

- All traces and artifacts are written to `shared/supervisor-poc/runs/<run_id>`.
- The sandbox app lives in `apps/supervisor-poc/sandbox` and is intentionally tiny
  to keep changes safe and auditable.
