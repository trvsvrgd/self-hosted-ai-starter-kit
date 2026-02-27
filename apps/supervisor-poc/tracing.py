from __future__ import annotations

import json
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict


@dataclass
class TraceWriter:
    base_dir: Path

    def ensure_run_dir(self, run_id: str) -> Path:
        run_dir = self.base_dir / "runs" / run_id
        run_dir.mkdir(parents=True, exist_ok=True)
        return run_dir

    def write_event(
        self,
        run_id: str,
        stage: str,
        event_type: str,
        payload: Dict[str, Any],
    ) -> None:
        run_dir = self.ensure_run_dir(run_id)
        event_path = run_dir / "trace.jsonl"
        event = {
            "ts": time.time(),
            "run_id": run_id,
            "stage": stage,
            "event_type": event_type,
            "payload": payload,
        }
        with event_path.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(event, ensure_ascii=True) + "\n")

    def write_artifact(self, run_id: str, name: str, payload: Dict[str, Any]) -> None:
        run_dir = self.ensure_run_dir(run_id)
        artifact_path = run_dir / f"{name}.json"
        with artifact_path.open("w", encoding="utf-8") as handle:
            json.dump(payload, handle, ensure_ascii=True, indent=2)


def read_feedback(feedback_path: Path, limit: int = 10) -> list[dict[str, Any]]:
    if not feedback_path.exists():
        return []
    items: list[dict[str, Any]] = []
    with feedback_path.open("r", encoding="utf-8") as handle:
        for line in handle:
            line = line.strip()
            if not line:
                continue
            try:
                items.append(json.loads(line))
            except json.JSONDecodeError:
                continue
    return items[-limit:]


def append_feedback(feedback_path: Path, entry: Dict[str, Any]) -> None:
    feedback_path.parent.mkdir(parents=True, exist_ok=True)
    with feedback_path.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(entry, ensure_ascii=True) + "\n")
