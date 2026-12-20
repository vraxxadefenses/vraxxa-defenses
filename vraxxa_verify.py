import hashlib
import json
import time
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

_SEEN_NONCES: dict[str, int] = {}


def canonical_args_hash(arguments: dict) -> str:
    raw = json.dumps(arguments, sort_keys=True, separators=(",", ":"), allow_nan=False).encode("utf-8")
    return hashlib.sha256(raw).hexdigest()


def verify_capability_receipt(
    receipt: dict,
    expected_tool: str,
    expected_arguments: dict,
    trusted_pubkey_hex: str,
    clock_skew_ns: int = 2_000_000_000,
) -> bool:
    if not isinstance(receipt, dict) or receipt.get("decision") != "ALLOW":
        raise ValueError("Receipt does not grant ALLOW capability")

    receipt_id = receipt.get("receipt_id", "")
    ts_ns = int(receipt.get("ts_ns", 0))
    expires_ns = int(receipt.get("expires_ns", 0))
    now_ns = time.time_ns()

    if not receipt_id or now_ns > (expires_ns + clock_skew_ns) or ts_ns > (now_ns + clock_skew_ns):
        raise ValueError("Capability receipt expired or invalid timestamp")

    if receipt.get("tool_name") != expected_tool:
        raise ValueError("Capability tool_name mismatch")

    if receipt.get("args_sha256") != canonical_args_hash(expected_arguments):
        raise ValueError("Capability arguments hash mismatch (tampered arguments)")

    for k, exp in list(_SEEN_NONCES.items()):
        if now_ns > exp:
            _SEEN_NONCES.pop(k, None)
    if receipt_id in _SEEN_NONCES:
        raise ValueError("Replay attack detected: receipt_id already consumed")

    envelope = {
        "args_sha256": receipt["args_sha256"],
        "chain_hash": receipt["chain_hash"],
        "decision": receipt["decision"],
        "epoch_id": receipt["epoch_id"],
        "expires_ns": expires_ns,
        "policy_sha256": receipt["policy_sha256"],
        "receipt_id": receipt_id,
        "session_id": receipt["session_id"],
        "tool_name": receipt["tool_name"],
        "ts_ns": ts_ns,
    }
    signing_payload = json.dumps(envelope, sort_keys=True, separators=(",", ":")).encode("utf-8")

    pub = Ed25519PublicKey.from_public_bytes(bytes.fromhex(trusted_pubkey_hex))
    pub.verify(bytes.fromhex(receipt["signature_ed25519"]), signing_payload)

    _SEEN_NONCES[receipt_id] = expires_ns + clock_skew_ns
    return True