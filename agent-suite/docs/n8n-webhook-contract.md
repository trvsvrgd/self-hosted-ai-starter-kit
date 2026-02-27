## n8n Webhook Contract

Configure a Webhook node in n8n to accept POST requests at:
- `/webhook/agent-dispatch` (or any path you set in `N8N_WEBHOOK_URL`)

### Request payload
```json
{
  "agent_id": "alpha",
  "task": "summarize",
  "payload": {
    "text": "..."
  }
}
```

### Expected behavior
- Use `agent_id` and `task` to route the workflow logic.
- Use `payload` for task-specific parameters.

### Response payload
Return JSON such as:
```json
{
  "status": "ok",
  "agent_id": "alpha",
  "result": { "summary": "..." }
}
```

If you return text, the coordinator will capture it as `raw`.
