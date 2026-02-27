import os
from pathlib import Path
from typing import Dict

from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse

from app.clients.n8n import N8nClient
from app.models import Agent, DispatchRequest, DispatchResponse


app = FastAPI(title="Agent Coordinator")

_agents: Dict[str, Agent] = {}
_n8n_client = N8nClient()


@app.get("/health")
def health() -> Dict[str, str]:
    return {"status": "ok"}


@app.get("/", response_class=HTMLResponse)
def ui_root() -> HTMLResponse:
    return _load_ui()


@app.get("/ui", response_class=HTMLResponse)
def ui() -> HTMLResponse:
    return _load_ui()


@app.get("/agents")
def list_agents() -> Dict[str, Agent]:
    return _agents


@app.post("/agents")
def register_agent(agent: Agent) -> Agent:
    _agents[agent.agent_id] = agent
    return agent


@app.post("/dispatch")
async def dispatch_task(request: DispatchRequest) -> DispatchResponse:
    if request.agent_id not in _agents:
        raise HTTPException(status_code=404, detail="Agent not found")

    payload = {
        "agent_id": request.agent_id,
        "task": request.task,
        "payload": request.payload,
    }
    n8n_response = await _n8n_client.dispatch_task(payload)
    message = "Dispatched to n8n webhook" if n8n_response is not None else "No webhook configured"
    return DispatchResponse(
        accepted=True,
        message=message,
        n8n_response=n8n_response,
    )


def _load_ui() -> HTMLResponse:
    ui_path = Path(__file__).parent / "web" / "index.html"
    if not ui_path.exists():
        return HTMLResponse("<h2>UI not found</h2>", status_code=404)

    return HTMLResponse(ui_path.read_text(encoding="utf-8"))
