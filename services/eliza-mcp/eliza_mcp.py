from __future__ import annotations

import os
import time
import uuid
from typing import Any, Optional, Tuple

import httpx
from fastmcp import FastMCP

mcp = FastMCP("eliza")

ELIZA_BASE_URL = os.getenv("ELIZA_BASE_URL", "http://localhost:3000").rstrip("/")
REQUEST_TIMEOUT = float(os.getenv("ELIZA_TIMEOUT_SECONDS", "30"))

_default_agent_cache: Optional[str] = None
_session_cache: dict[Tuple[str, str], str] = {}


def _url(path: str) -> str:
    return f"{ELIZA_BASE_URL}{path}"


def _request(method: str, path: str, **kwargs: Any) -> Any:
    with httpx.Client(timeout=REQUEST_TIMEOUT) as client:
        response = client.request(method, _url(path), **kwargs)
        response.raise_for_status()
        if response.headers.get("content-type", "").startswith("application/json"):
            return response.json()
        return response.text


def _get_default_agent_id() -> str:
    global _default_agent_cache
    if _default_agent_cache:
        return _default_agent_cache
    payload = _request("GET", "/api/agents")
    agents = payload.get("data", {}).get("agents", []) if isinstance(payload, dict) else []
    if not agents:
        raise RuntimeError("Eliza API returned no agents.")
    _default_agent_cache = agents[0]["id"]
    return _default_agent_cache


@mcp.tool
def health_check() -> dict[str, Any]:
    """Check whether Eliza is reachable."""
    result = _request("GET", "/health")
    return {"base_url": ELIZA_BASE_URL, "result": result}


@mcp.tool
def list_agents() -> dict[str, Any]:
    """List available Eliza agents."""
    return _request("GET", "/api/agents")


@mcp.tool
def create_session(
    agent_id: str,
    user_id: Optional[str] = None,
    timeout_minutes: Optional[int] = None,
    auto_renew: Optional[bool] = None,
    max_duration_minutes: Optional[int] = None,
    warning_threshold_minutes: Optional[int] = None,
    metadata: Optional[dict[str, Any]] = None,
) -> dict[str, Any]:
    """Create a messaging session for an agent and user."""
    resolved_user_id = user_id or str(uuid.uuid4())
    timeout_config: dict[str, Any] = {}
    if timeout_minutes is not None:
        timeout_config["timeoutMinutes"] = timeout_minutes
    if auto_renew is not None:
        timeout_config["autoRenew"] = auto_renew
    if max_duration_minutes is not None:
        timeout_config["maxDurationMinutes"] = max_duration_minutes
    if warning_threshold_minutes is not None:
        timeout_config["warningThresholdMinutes"] = warning_threshold_minutes

    payload: dict[str, Any] = {
        "agentId": agent_id,
        "userId": resolved_user_id,
    }
    if timeout_config:
        payload["timeoutConfig"] = timeout_config
    if metadata:
        payload["metadata"] = metadata

    response = _request("POST", "/api/messaging/sessions", json=payload)
    response["userId"] = resolved_user_id
    return response


@mcp.tool
def send_message(
    session_id: str,
    content: str,
    metadata: Optional[dict[str, Any]] = None,
    attachments: Optional[list[Any]] = None,
) -> dict[str, Any]:
    """Send a message to an existing Eliza session."""
    payload: dict[str, Any] = {"content": content}
    if metadata:
        payload["metadata"] = metadata
    if attachments:
        payload["attachments"] = attachments
    return _request("POST", f"/api/messaging/sessions/{session_id}/messages", json=payload)


@mcp.tool
def get_messages(
    session_id: str,
    limit: int = 50,
    before: Optional[int] = None,
    after: Optional[int] = None,
) -> dict[str, Any]:
    """Fetch messages for a session."""
    params: dict[str, Any] = {"limit": limit}
    if before is not None:
        params["before"] = before
    if after is not None:
        params["after"] = after
    return _request("GET", f"/api/messaging/sessions/{session_id}/messages", params=params)


@mcp.tool
def chat(
    message: str,
    agent_id: Optional[str] = None,
    user_id: Optional[str] = None,
    session_id: Optional[str] = None,
    poll_seconds: float = 0.0,
    poll_attempts: int = 0,
) -> dict[str, Any]:
    """Send a message, optionally creating or reusing a session."""
    resolved_agent_id = agent_id or _get_default_agent_id()
    resolved_user_id = user_id or str(uuid.uuid4())
    resolved_session_id = session_id

    if not resolved_session_id:
        cache_key = (resolved_agent_id, resolved_user_id)
        resolved_session_id = _session_cache.get(cache_key)
        if not resolved_session_id:
            session = create_session(agent_id=resolved_agent_id, user_id=resolved_user_id)
            resolved_session_id = session["sessionId"]
            _session_cache[cache_key] = resolved_session_id

    send_result = send_message(resolved_session_id, message)
    messages = None

    if poll_attempts > 0 and poll_seconds > 0:
        cursor = None
        if isinstance(send_result, dict):
            user_msg = send_result.get("userMessage", {})
            cursor = user_msg.get("created_at") or user_msg.get("createdAt")
        for _ in range(poll_attempts):
            time.sleep(poll_seconds)
            messages = get_messages(
                resolved_session_id,
                after=int(cursor) if cursor else None,
            )
            if messages and messages.get("messages"):
                break

    return {
        "session_id": resolved_session_id,
        "agent_id": resolved_agent_id,
        "user_id": resolved_user_id,
        "send_result": send_result,
        "messages": messages,
    }


if __name__ == "__main__":
    mcp.run()
