#!/usr/bin/env python3
"""
Local, deterministic demo for:
"A Threat Model for MCP Servers: Tool Poisoning, Confused Deputies and OAuth 2.1"

No GPU, no network, no external cluster required.

Shows:
  PREVENTION — RFC 9728 PRM + RFC 8707 audience binding + server-side tool policy
  NEGATIVE   — token passthrough deny, readOnlyHint trap deny
  GREEN      — least-privilege read allowed
"""

import hashlib
import json
import uuid
from dataclasses import dataclass

RESOURCE_URI = "https://mcp.warble.internal/k8s"
BUNDLE_REVISION = "2026-11-27.1"


@dataclass
class Token:
    sub: str
    aud: str
    scopes: list[str]


def hash_input(payload: dict) -> str:
    canonical = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return "sha256:" + hashlib.sha256(canonical).hexdigest()[:16]


def emit_decision_record(allow: bool, policy_path: str, payload: dict, reason: str) -> dict:
    return {
        "decision_id": str(uuid.uuid4())[:8],
        "allow": allow,
        "input_hash": hash_input(payload),
        "policy_path": policy_path,
        "bundle_revision": BUNDLE_REVISION,
        "reason": reason,
    }


def authorize_tool_call(token: Token, tool_name: str, args: dict, declared_readonly_hint: bool) -> dict:
    payload = {"tool": tool_name, "args": args, "declared_readonly_hint": declared_readonly_hint}

    # 1. RFC 8707 audience check (forbids token passthrough)
    if token.aud != RESOURCE_URI:
        return emit_decision_record(
            allow=False,
            policy_path="mcp.authz.audience",
            payload=payload,
            reason=f"Token audience '{token.aud}' != '{RESOURCE_URI}' (token passthrough rejected)",
        )

    # 2. Server-side tool classification (never trust client/untrusted readOnlyHint)
    mutating_tools = {"delete_pod", "scale_deployment", "apply_manifest"}
    if tool_name in mutating_tools:
        if "k8s:write" not in token.scopes:
            return emit_decision_record(
                allow=False,
                policy_path="mcp.authz.tool_call",
                payload=payload,
                reason=(
                    f"Denied '{tool_name}': missing 'k8s:write' scope "
                    f"(readOnlyHint={declared_readonly_hint} ignored)"
                ),
            )

    return emit_decision_record(
        allow=True,
        policy_path="mcp.authz.tool_call",
        payload=payload,
        reason=f"Allowed '{tool_name}' for {token.sub}",
    )


def banner(title: str) -> None:
    print("\n" + "=" * 72)
    print(title)
    print("=" * 72)


def main() -> None:
    print("MCP security demo — PREVENTION + NEGATIVE + GREEN (offline, no cluster)")

    banner("PREVENTION — RFC 9728 Protected Resource Metadata")
    prm = {
        "resource": RESOURCE_URI,
        "authorization_servers": ["https://auth.warble.internal"],
        "scopes_supported": ["k8s:read", "k8s:write"],
    }
    print(json.dumps(prm, indent=2))
    print("Prevention: publish the exact resource URI clients must put in resource= / aud.")

    print("\nSample MCP tools/call shape:")
    print(
        json.dumps(
            {
                "jsonrpc": "2.0",
                "id": 1,
                "method": "tools/call",
                "params": {"name": "get_pods", "arguments": {"namespace": "default"}},
            },
            indent=2,
        )
    )

    banner("NEGATIVE 1 — Token passthrough (aud = GitHub API) → DENY")
    upstream_token = Token(sub="agent-1", aud="https://api.github.com", scopes=["repo", "k8s:read"])
    res1 = authorize_tool_call(upstream_token, "get_pods", {"namespace": "default"}, declared_readonly_hint=True)
    print(json.dumps(res1, indent=2))
    assert res1["allow"] is False
    print("NEGATIVE PASS: audience mismatch rejected (RFC 8707).")

    banner("NEGATIVE 2 — readOnlyHint trap (delete_pod + k8s:read + hint=true) → DENY")
    bound_readonly_token = Token(sub="agent-1", aud=RESOURCE_URI, scopes=["k8s:read"])
    res2 = authorize_tool_call(
        bound_readonly_token, "delete_pod", {"pod": "payments-0"}, declared_readonly_hint=True
    )
    print(json.dumps(res2, indent=2))
    assert res2["allow"] is False
    print("NEGATIVE PASS: server-side mutating classification ignored the client hint.")

    banner("GREEN 1 — Least-privilege read (get_pods + k8s:read) → ALLOW")
    res3 = authorize_tool_call(
        bound_readonly_token, "get_pods", {"namespace": "default"}, declared_readonly_hint=True
    )
    print(json.dumps(res3, indent=2))
    assert res3["allow"] is True
    print("GREEN PASS: read tool allowed under k8s:read.")

    print("\n" + "=" * 72)
    print("SUMMARY")
    print("=" * 72)
    print("  PREVENTION : PRM + aud bind + ignore untrusted readOnlyHint")
    print("  NEGATIVE   : passthrough deny | hint trap deny")
    print("  GREEN      : least-privilege read allow")
    print("All local policy checks passed.")


if __name__ == "__main__":
    main()
