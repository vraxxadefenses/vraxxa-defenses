import json
import urllib.request

SIDECAR_URL = "http://127.0.0.1:8443/v1/arbitrate"


class VraxxaBoundaryError(Exception):
    pass


def arbitrate_tool_call(
    session_id: str,
    tool_name: str,
    arguments: dict,
    sidecar_url: str = SIDECAR_URL,
    timeout: float = 0.05,
) -> dict:
    payload = json.dumps({
        "session_id": session_id,
        "tool_name": tool_name,
        "arguments": arguments,
    }).encode("utf-8")

    req = urllib.request.Request(
        sidecar_url,
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST",
    )

    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            verdict = json.loads(resp.read().decode("utf-8"))
    except Exception as exc:
        raise VraxxaBoundaryError(f"Fail-closed boundary trigger: {exc}") from exc

    if verdict.get("decision") != "ALLOW":
        raise VraxxaBoundaryError(f"Blocked by VRAXXA: {verdict.get('reason')}")

    return verdict
