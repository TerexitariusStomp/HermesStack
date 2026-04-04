from __future__ import annotations

import json
import os
import threading
import time
import uuid
from typing import Any, Dict, Optional

import httpx
from fastmcp import FastMCP

mcp = FastMCP("deerflow")

DEERFLOW_URL = os.getenv("DEERFLOW_URL", "http://localhost:2026").rstrip("/")
DEERFLOW_GATEWAY_URL = os.getenv("DEERFLOW_GATEWAY_URL", DEERFLOW_URL).rstrip("/")
DEERFLOW_LANGGRAPH_URL = os.getenv("DEERFLOW_LANGGRAPH_URL", f"{DEERFLOW_URL}/api/langgraph").rstrip("/")
REQUEST_TIMEOUT = float(os.getenv("DEERFLOW_TIMEOUT_SECONDS", "30"))

_tasks: Dict[str, Dict[str, Any]] = {}
_tasks_lock = threading.Lock()


def _extract_ai_text(messages: list[Any]) -> Optional[str]:
    for msg in reversed(messages or []):
        role = msg.get("role") or msg.get("type")
        if role in ("assistant", "ai"):
            content = msg.get("content")
            if isinstance(content, str):
                return content
            if isinstance(content, list):
                parts = []
                for item in content:
                    if isinstance(item, dict) and item.get("type") == "text":
                        parts.append(item.get("text", ""))
                if parts:
                    return "".join(parts).strip()
    return None


def _run_task(task_id: str, thread_id: str, message: str, model_name: Optional[str], mode: str) -> None:
    status = "running"
    last_ai = None
    error = None

    thinking_enabled = mode in ("standard", "pro", "ultra")
    is_plan_mode = mode in ("pro", "ultra")

    payload = {
        "input": {"messages": [{"role": "user", "content": message}]},
        "config": {
            "configurable": {
                "thinking_enabled": thinking_enabled,
                "is_plan_mode": is_plan_mode,
            }
        },
        "stream_mode": ["values", "messages", "messages-tuple"],
    }
    if model_name:
        payload["config"]["configurable"]["model_name"] = model_name

    url = f"{DEERFLOW_LANGGRAPH_URL}/threads/{thread_id}/runs/stream"

    try:
        with httpx.Client(timeout=None) as client:
            with client.stream("POST", url, json=payload) as response:
                response.raise_for_status()
                current_event = None
                for line in response.iter_lines():
                    if not line:
                        continue
                    if line.startswith("event:"):
                        current_event = line.split(":", 1)[1].strip()
                        continue
                    if line.startswith("data:"):
                        data = line.split(":", 1)[1].strip()
                        if not data or data == "[DONE]":
                            continue
                        try:
                            payload = json.loads(data)
                        except json.JSONDecodeError:
                            continue
                        if current_event == "values":
                            candidate = _extract_ai_text(payload.get("messages", []))
                            if candidate:
                                last_ai = candidate
                        elif current_event in ("messages", "messages-tuple"):
                            role = payload.get("role") or payload.get("type")
                            if role in ("assistant", "ai"):
                                content = payload.get("content")
                                if isinstance(content, str):
                                    last_ai = content
                status = "completed"
    except Exception as exc:
        status = "failed"
        error = str(exc)

    with _tasks_lock:
        record = _tasks.get(task_id, {})
        record.update({
            "status": status,
            "result": last_ai,
            "error": error,
            "finished_at": time.time(),
        })
        _tasks[task_id] = record


@mcp.tool
def health_check() -> dict[str, Any]:
    """Check whether DeerFlow is reachable."""
    with httpx.Client(timeout=REQUEST_TIMEOUT) as client:
        response = client.get(f"{DEERFLOW_GATEWAY_URL}/health")
        response.raise_for_status()
        return {"base_url": DEERFLOW_GATEWAY_URL, "result": response.json()}


@mcp.tool
def create_task(message: str, mode: str = "pro", model_name: Optional[str] = None) -> dict[str, Any]:
    """Create a DeerFlow task and run it asynchronously."""
    with httpx.Client(timeout=REQUEST_TIMEOUT) as client:
        thread_resp = client.post(f"{DEERFLOW_LANGGRAPH_URL}/threads", json={})
        thread_resp.raise_for_status()
        thread_id = thread_resp.json().get("thread_id")
        if not thread_id:
            raise RuntimeError("DeerFlow did not return a thread_id")

    task_id = str(uuid.uuid4())
    record = {
        "task_id": task_id,
        "thread_id": thread_id,
        "status": "running",
        "created_at": time.time(),
        "result": None,
        "error": None,
    }
    with _tasks_lock:
        _tasks[task_id] = record

    thread = threading.Thread(
        target=_run_task,
        args=(task_id, thread_id, message, model_name, mode),
        daemon=True,
    )
    thread.start()

    return {"task_id": task_id, "thread_id": thread_id, "status": "running"}


@mcp.tool
def get_task_status(task_id: str) -> dict[str, Any]:
    """Get task status and metadata."""
    with _tasks_lock:
        record = _tasks.get(task_id)
    if not record:
        return {"task_id": task_id, "status": "not_found"}
    return {
        "task_id": task_id,
        "thread_id": record.get("thread_id"),
        "status": record.get("status"),
        "error": record.get("error"),
    }


@mcp.tool
def get_task_result(task_id: str) -> dict[str, Any]:
    """Get the final task result if completed."""
    with _tasks_lock:
        record = _tasks.get(task_id)
    if not record:
        return {"task_id": task_id, "status": "not_found"}
    return {
        "task_id": task_id,
        "thread_id": record.get("thread_id"),
        "status": record.get("status"),
        "result": record.get("result"),
        "error": record.get("error"),
    }


if __name__ == "__main__":
    mcp.run()
