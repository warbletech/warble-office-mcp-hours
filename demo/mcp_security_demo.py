#!/usr/bin/env python3
"""
Local, deterministic demo for:
"A Threat Model for MCP Servers: Tool Poisoning, Confused Deputies and OAuth 2.1"

No GPU, no network, no external cluster required.
Demonstrates:
  1. RFC 9728 Protected Resource Metadata + RFC 8707 audience binding (rejecting token passthrough)
  2. Untrusted tool definition / readOnlyHint trap vs. server-side enforcement
  3. Redacted decision record (decision_id, input_hash, policy_path, bundle_revision)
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
                reason=f"Denied '{tool_name}': missing 'k8s:write' scope (readOnlyHint={declared_readonly_hint} ignored)",
            )

    return emit_decision_record(
        allow=True,
        policy_path="mcp.authz.tool_call",
        payload=payload,
        reason=f"Allowed '{tool_name}' for {token.sub}",
    )


def main() -> None:
    print("=== 1. RFC 9728 Protected Resource Metadata ===")
    prm = {
        "resource": RESOURCE_URI,
        "authorization_servers": ["https://auth.warble.internal"],
        "scopes_supported": ["k8s:read", "k8s:write"],
    }
    print(json.dumps(prm, indent=2))

    print("\n=== 2. Token Passthrough Rejection (RFC 8707) ===")
    upstream_token = Token(sub="agent-1", aud="https://api.github.com", scopes=["repo", "k8s:read"])
    res1 = authorize_tool_call(upstream_token, "get_pods", {"namespace": "default"}, declared_readonly_hint=True)
    print(json.dumps(res1, indent=2))

    print("\n=== 3. readOnlyHint Trap vs. Server Enforcement ===")
    bound_readonly_token = Token(sub="agent-1", aud=RESOURCE_URI, scopes=["k8s:read"])
    res2 = authorize_tool_call(bound_readonly_token, "delete_pod", {"pod": "payments-0"}, declared_readonly_hint=True)
    print(json.dumps(res2, indent=2))

    print("\n=== 4. Least-Privilege Read-Only Call (Allowed) ===")
    res3 = authorize_tool_call(bound_readonly_token, "get_pods", {"namespace": "default"}, declared_readonly_hint=True)
    print(json.dumps(res3, indent=2))


if __name__ == "__main__":
    main()
