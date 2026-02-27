from __future__ import annotations

import json
import os
import time
import uuid
from pathlib import Path
from typing import Any, Dict, Optional

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from agents import (
    AgentContext,
    LLMClient,
    architect,
    developer,
    evaluate_run,
    product_manager,
    product_owner,
    qa,
)
from metrics import sample_system_metrics
from tracing import TraceWriter, append_feedback, read_feedback


REPO_ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = Path(
    os.getenv("SUPERVISOR_POC_DATA_DIR", REPO_ROOT / "shared" / "supervisor-poc")
)
SANDBOX_DIR = Path(__file__).resolve().parent / "sandbox"
FEEDBACK_PATH = DATA_DIR / "feedback.jsonl"
STATUS_PATH = DATA_DIR / "latest_status.json"

OLLAMA_URL = os.getenv("SUPERVISOR_POC_OLLAMA_URL", "http://localhost:11434")
OLLAMA_MODEL = os.getenv("SUPERVISOR_POC_MODEL", "llama3.2")
LLM_DISABLED = os.getenv("SUPERVISOR_POC_LLM_DISABLED", "false").lower() == "true"

DATA_DIR.mkdir(parents=True, exist_ok=True)

app = FastAPI(title="Supervisor Agent POC")
trace_writer = TraceWriter(DATA_DIR)


class CycleRequest(BaseModel):
    goal: Optional[str] = Field(default=None, description="Optional run goal")


class FeedbackRequest(BaseModel):
    message: str
    source: str = "manual"
    metadata: Dict[str, Any] = Field(default_factory=dict)


def _write_status(payload: Dict[str, Any]) -> None:
    with STATUS_PATH.open("w", encoding="utf-8") as handle:
        json.dump(payload, handle, ensure_ascii=True, indent=2)


def _load_status() -> Dict[str, Any]:
    if not STATUS_PATH.exists():
        return {"status": "idle"}
    with STATUS_PATH.open("r", encoding="utf-8") as handle:
        return json.load(handle)


@app.get("/health")
def health() -> Dict[str, Any]:
    return {"status": "ok"}


@app.get("/status")
def status() -> Dict[str, Any]:
    return _load_status()


@app.post("/feedback")
def feedback(payload: FeedbackRequest) -> Dict[str, Any]:
    entry = {
        "ts": time.time(),
        "message": payload.message,
        "source": payload.source,
        "metadata": payload.metadata,
    }
    append_feedback(FEEDBACK_PATH, entry)
    return {"status": "recorded"}


@app.post("/run-cycle")
def run_cycle(payload: CycleRequest) -> Dict[str, Any]:
    run_id = time.strftime("%Y%m%d-%H%M%S") + "-" + uuid.uuid4().hex[:8]
    llm_url = "" if LLM_DISABLED else OLLAMA_URL
    llm = LLMClient(base_url=llm_url, model=OLLAMA_MODEL)

    feedback_items = read_feedback(FEEDBACK_PATH)
    ctx = AgentContext(
        run_id=run_id,
        feedback=feedback_items,
        sandbox_dir=SANDBOX_DIR,
        llm=llm,
    )

    trace_writer.write_event(run_id, "supervisor", "start", {"goal": payload.goal})
    metrics_before = sample_system_metrics()
    trace_writer.write_event(run_id, "metrics", "sample_before", metrics_before)

    try:
        pm_output = product_manager(ctx)
        trace_writer.write_event(run_id, "pm", "output", pm_output)

        po_output = product_owner(ctx, pm_output)
        trace_writer.write_event(run_id, "po", "output", po_output)

        arch_output = architect(ctx, po_output.get("requirements", ""))
        trace_writer.write_event(run_id, "architect", "output", arch_output)

        dev_output = developer(ctx, po_output.get("requirements", ""))
        trace_writer.write_event(run_id, "developer", "output", dev_output)

        qa_output = qa(ctx)
        trace_writer.write_event(run_id, "qa", "output", qa_output)

        evaluation = evaluate_run(qa_output)
        trace_writer.write_event(run_id, "evaluation", "output", evaluation)

        metrics_after = sample_system_metrics()
        trace_writer.write_event(run_id, "metrics", "sample_after", metrics_after)

        summary = {
            "run_id": run_id,
            "status": "completed",
            "pm": pm_output,
            "requirements": po_output.get("requirements", ""),
            "architecture": arch_output.get("architecture", ""),
            "changes": dev_output.get("changes", []),
            "qa": qa_output,
            "evaluation": evaluation,
            "metrics_before": metrics_before,
            "metrics_after": metrics_after,
        }
        trace_writer.write_artifact(run_id, "summary", summary)
        _write_status(summary)
        return summary
    except Exception as exc:
        error_payload = {"run_id": run_id, "status": "failed", "error": str(exc)}
        trace_writer.write_event(run_id, "supervisor", "error", error_payload)
        _write_status(error_payload)
        raise HTTPException(status_code=500, detail=str(exc))
