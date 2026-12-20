# VRAXXA Defenses — Auditable Client Shim & Ed25519 Capability Verifier (v2.0)

Deterministic, zero-egress runtime containment perimeter for autonomous AI agents and MCP tool servers.

- **`vraxxa_shim.py` (45 LOC, Python stdlib only):** Minimal pre-execution IPC connector (`json` + `urllib.request`, explicit `ProxyHandler({})`, strict `FAIL_CLOSED` timeout enforcement, no access to host `os.environ` secrets).
- **`vraxxa_verify.py` (Downstream Ed25519 Verifier):** Verifies canonical Ed25519 capability tokens at the MCP / tool executor boundary over `(receipt_id, ts_ns, expires_ns, epoch_id, policy_sha256, session_id, tool_name, args_sha256, decision, chain_hash)` to prevent client-side shim bypass, argument tampering, and replay attacks.

## Isolated Docker Verification Telemetry (Core v2.0)

Measured inside an isolated bridge network (`internal: true`, `read_only: true`, `cap_drop: ALL`, `0.50` vCPU / `256 MB` RAM limit, `n = 200` sequential IPC arbitrations on port `8443`):

| Metric / Invariant | Result |
| :--- | :--- |
| **IPC Arbitration Latency (`n=200`)** | `p50 = 2.87 ms` · `p95 = 3.92 ms` · `p99 = 22.34 ms` |
| **Downstream Ed25519 Capability Token** | Verified (`Tamper = REJECTED`, `Replay = REJECTED`) |
| **Recursive Encoding DLP (`depth=3`)** | Blocks double-Base64, whitespace-split blobs, Hex & Shannon high-entropy tokens |
| **Strict Canonical JSON Guard** | Blocks duplicate-key JSON smuggling & invisible format characters |
| **Cross-Session Stateful Sliding Window** | Container-IP correlation blocks split secrets & cumulative byte budgets (`NEAR_THRESHOLD` telemetry) |
| **Deterministic Taint Flow** | Blocks `privileged_write` / `external_send` following `untrusted_external_read` |
| **Fail-Closed & Canary Quarantine** | Unreachable socket halts in `0.57 ms` · Canary honeytoken quarantines origin IP (`3.43 ms` fast-reject) |

## Enterprise Private VPC Evaluation

To request the self-hosted 14-day Private VPC Evaluation Kit (`vraxxa-partner-kit.zip`), visit **[vraxxadefenses.com](https://vraxxadefenses.com)** or contact **`contact@vraxxadefenses.com`**.

---
*VRAXXA DEFENSES — A Mathias-Saeder Group Division.*