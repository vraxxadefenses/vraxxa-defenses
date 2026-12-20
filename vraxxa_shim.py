"""VRAXXA Defenses — Deterministic out-of-process IPC client shim."""
import json
import os
import urllib.request

SIDECAR_URL = os.environ.get("VRAXXA_SIDECAR_URL", "http://127.0.0.1:8443/v1/arbitrate")
_OPENER = urllib.request.build_opener(urllib.request.ProxyHandler({}))

class VraxxaBoundaryError(Exception):
    pass

def arbitrate_tool_call(
    session_id: str,
    tool_name: str,
    arguments: dict,
    sidecar_url: str = SIDECAR_URL,
    timeout: float = 0.05,
) -> dict:
    if not isinstance(session_id, str) or not session_id.strip():
        raise VraxxaBoundaryError("Fail-closed boundary trigger: invalid session_id")
    if not isinstance(tool_name, str) or not tool_name.strip():
        raise VraxxaBoundaryError("Fail-closed boundary trigger: invalid tool_name")
    if not isinstance(arguments, dict):
        raise VraxxaBoundaryError("Fail-closed boundary trigger: arguments must be a dict")
    try:
        payload = json.dumps(
            {"session_id": session_id, "tool_name": tool_name, "arguments": arguments},
            allow_nan=False,
            separators=(",", ":"),
        ).encode("utf-8")
        req = urllib.request.Request(
            sidecar_url, data=payload, headers={"Content-Type": "application/json"}, method="POST"
        )
        with _OPENER.open(req, timeout=timeout) as resp:
            if resp.status != 200:
                raise VraxxaBoundaryError(f"Unexpected arbitrator status: {resp.status}")
            verdict = json.loads(resp.read(65536).decode("utf-8"))
    except VraxxaBoundaryError:
        raise
    except Exception as exc:
        raise VraxxaBoundaryError(f"Fail-closed boundary trigger: {exc}") from exc

    if not isinstance(verdict, dict) or verdict.get("decision") != "ALLOW":
        reason = verdict.get("reason", "invalid_verdict") if isinstance(verdict, dict) else "malformed_verdict"
        raise VraxxaBoundaryError(f"Blocked by VRAXXA: {reason}")
    return verdict
