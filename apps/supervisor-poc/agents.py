from __future__ import annotations

import json
import re
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, List

import requests


@dataclass
class LLMClient:
    base_url: str
    model: str
    timeout_s: int = 60

    def generate(self, prompt: str, system: str | None = None) -> str:
        if not self.base_url:
            return "LLM disabled. Provide manual guidance via /feedback."
        payload: Dict[str, Any] = {
            "model": self.model,
            "prompt": prompt,
            "stream": False,
        }
        if system:
            payload["system"] = system
        response = requests.post(
            f"{self.base_url}/api/generate",
            json=payload,
            timeout=self.timeout_s,
        )
        response.raise_for_status()
        return response.json().get("response", "")


@dataclass
class AgentContext:
    run_id: str
    feedback: List[Dict[str, Any]]
    sandbox_dir: Path
    llm: LLMClient


def _sanitize_text(text: str) -> str:
    text = text.strip()
    return re.sub(r"\s+", " ", text)


def product_manager(ctx: AgentContext) -> Dict[str, Any]:
    feedback_blob = json.dumps(ctx.feedback[-5:], ensure_ascii=True, indent=2)
    prompt = (
        "You are a product manager. Review recent feedback and ask 3 short "
        "questions to clarify needs. Then summarize the inferred need in one sentence.\n\n"
        f"Feedback:\n{feedback_blob}\n"
        "Output format:\nQuestions:\n- ...\nNeed: ...\n"
    )
    response = ctx.llm.generate(prompt)
    return {"questions": response, "need": _sanitize_text(response)}


def product_owner(ctx: AgentContext, pm_output: Dict[str, Any]) -> Dict[str, Any]:
    prompt = (
        "You are a product owner. Convert the PM need into 3 numbered requirements. "
        "Keep them specific and testable.\n\n"
        f"PM Output:\n{pm_output.get('questions','')}\n"
        "Output format:\n1. ...\n2. ...\n3. ...\n"
    )
    response = ctx.llm.generate(prompt)
    return {"requirements": response}


def architect(ctx: AgentContext, requirements: str) -> Dict[str, Any]:
    prompt = (
        "You are a software architect. Propose a minimal, efficient change to "
        "the sandbox app to meet the requirements. Include constraints and risks.\n\n"
        f"Requirements:\n{requirements}\n"
    )
    response = ctx.llm.generate(prompt)
    return {"architecture": response}


def _bump_version(content: str) -> str:
    match = re.search(r'VERSION\\s*=\\s*"(\\d+)\\.(\\d+)\\.(\\d+)"', content)
    if not match:
        return content
    major, minor, patch = match.groups()
    new_version = f'{major}.{minor}.{int(patch) + 1}'
    return re.sub(
        r'VERSION\\s*=\\s*".*?"',
        f'VERSION = "{new_version}"',
        content,
        count=1,
    )


def _ensure_formal_greeting(app_content: str) -> str:
    if "def greet_formal" in app_content:
        return app_content
    addition = (
        "\\n\\n"
        "def greet_formal(name: str) -> str:\\n"
        "    return f\"Hello, {name}.\"\\n"
    )
    return app_content.rstrip() + addition


def _ensure_formal_test(test_content: str) -> str:
    if "greet_formal" in test_content:
        return test_content
    addition = (
        "\\n\\n"
        "def test_greet_formal():\\n"
        "    assert greet_formal(\"Ada\") == \"Hello, Ada.\"\\n"
    )
    return test_content.rstrip() + addition


def _uppercase_greeting(app_content: str) -> str:
    return re.sub(
        r'return f"Hello, \\{name\\}!"',
        'return f"Hello, {name}!".upper()',
        app_content,
        count=1,
    )


def developer(ctx: AgentContext, requirements: str) -> Dict[str, Any]:
    app_path = ctx.sandbox_dir / "app.py"
    test_path = ctx.sandbox_dir / "test_app.py"
    app_content = app_path.read_text(encoding="utf-8")
    test_content = test_path.read_text(encoding="utf-8")

    changes: List[str] = []
    lower_req = requirements.lower()

    if "formal" in lower_req or "polite" in lower_req:
        app_content = _ensure_formal_greeting(app_content)
        test_content = _ensure_formal_test(test_content)
        changes.append("Added greet_formal and test")
    elif "uppercase" in lower_req or "caps" in lower_req:
        app_content = _uppercase_greeting(app_content)
        changes.append("Updated greet to uppercase")
    else:
        app_content = _bump_version(app_content)
        changes.append("Bumped VERSION")

    app_path.write_text(app_content, encoding="utf-8")
    test_path.write_text(test_content, encoding="utf-8")

    return {"changes": changes}


def qa(ctx: AgentContext) -> Dict[str, Any]:
    result = subprocess.run(
        [sys.executable, "-m", "pytest", "test_app.py"],
        cwd=ctx.sandbox_dir,
        capture_output=True,
        text=True,
        timeout=120,
    )
    return {
        "exit_code": result.returncode,
        "stdout": result.stdout[-2000:],
        "stderr": result.stderr[-2000:],
    }


def evaluate_run(qa_result: Dict[str, Any]) -> Dict[str, Any]:
    score = 1.0 if qa_result.get("exit_code") == 0 else 0.4
    return {
        "score": score,
        "passed": qa_result.get("exit_code") == 0,
        "notes": "Tests passed" if score == 1.0 else "Tests failed",
    }
