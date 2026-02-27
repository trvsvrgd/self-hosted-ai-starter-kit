## Agent Suite (Companion Repo)

This folder is a **separate repo template** for a local agent suite that
coordinates agents and calls n8n workflows through webhooks. It aligns with the
starter kit by joining the same Docker network (`demo`).

### Prerequisites
- The starter kit stack is running (`docker compose --profile cpu up` or GPU).
- The `demo` network exists (created by the starter kit compose).

### Quick start
1. Copy environment variables:
   - `cp .env.example .env`
2. Start the coordinator:
   - `docker compose up --build`
3. Open the coordinator UI:
   - <http://localhost:8010/>

### How it integrates with the starter kit
- Uses the external `demo` network to resolve hostnames:
  - `n8n` at `http://n8n:5678`
  - `qdrant` at `http://qdrant:6333`
  - `ollama` at `http://ollama:11434`
- Sends tasks to n8n via the webhook configured in `N8N_WEBHOOK_URL`.

### Webhook contract (n8n)
The coordinator sends this JSON to the n8n webhook:

```json
{
  "agent_id": "alpha",
  "task": "summarize",
  "payload": { "text": "..." }
}
```

The webhook can respond with JSON (preferred) or text. The coordinator will
include the response in `/dispatch`.

### Project layout
- `docker-compose.yml` - coordinator service on the external `demo` network
- `services/coordinator` - FastAPI app + minimal web UI
- `.env.example` - shared configuration with starter kit endpoints

### Next steps
- Add real agent workers as separate services.
- Create dedicated n8n workflows per agent task.
