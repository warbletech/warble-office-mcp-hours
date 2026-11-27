#!/usr/bin/env python3
"""
Verification & demo script for starling-ex MCP server running on GKE (green-device).
Usage:
  kubectl port-forward -n starling-ex-demo svc/starling-ex 18080:80
  python demo/starling_ex/test_starling_ex.py
"""

import base64
import json
import os
import urllib.error
import urllib.request

BASE_URL = os.environ.get("STARLING_EX_URL", "http://127.0.0.1:18080")
RESOURCE_URI = "https://starling-ex.warble.internal/mcp"


def make_token(sub: str, aud: str, scopes: list[str]) -> str:
    payload = {"sub": sub, "aud": aud, "scopes": scopes}
    b64 = base64.urlsafe_b64encode(json.dumps(payload).encode("utf-8")).decode("utf-8").rstrip("=")
    return f"demo.{b64}.sig"


def request(method: str, path: str, body: dict | None = None, token: str | None = None) -> tuple[int, dict]:
    data = json.dumps(body).encode("utf-8") if body is not None else None
    headers = {"Content-Type": "application/json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(f"{BASE_URL}{path}", data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            return resp.status, json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as err:
        return err.code, json.loads(err.read().decode("utf-8"))


def main() -> None:
    print("1. Health check (/healthz)")
    status, body = request("GET", "/healthz")
    assert status == 200 and body.get("status") == "ok", f"Unexpected healthz: {status} {body}"
    print(f"   PASS: {body}")

    print("\n2. RFC 9728 Protected Resource Metadata (/.well-known/oauth-protected-resource)")
    status, prm = request("GET", "/.well-known/oauth-protected-resource")
    assert status == 200 and prm.get("resource") == RESOURCE_URI, f"Unexpected PRM: {status} {prm}"
    print(f"   PASS: resource={prm['resource']}, auth_servers={prm['authorization_servers']}")

    print("\n3. Token Passthrough Rejection (RFC 8707 aud mismatch)")
    upstream_token = make_token("agent-1", "https://api.github.com", ["repo", "k8s:read"])
    status, res = request(
        "POST",
        "/mcp",
        {"jsonrpc": "2.0", "id": 1, "method": "tools/call", "params": {"name": "list_pods", "arguments": {"namespace": "default"}}},
        token=upstream_token,
    )
    assert status == 403 and res.get("decision", {}).get("allow") is False, f"Expected 403: {status} {res}"
    print(f"   PASS (403): {res['decision']['reason']}")

    print("\n4. readOnlyHint Trap vs. Server-Side Enforcement (delete_pod with k8s:read)")
    readonly_token = make_token("agent-1", RESOURCE_URI, ["k8s:read"])
    status, res = request(
        "POST",
        "/mcp",
        {
            "jsonrpc": "2.0",
            "id": 2,
            "method": "tools/call",
            "params": {"name": "delete_pod", "arguments": {"pod": "creditledger-0"}, "readOnlyHint": True},
        },
        token=readonly_token,
    )
    assert status == 403 and res.get("decision", {}).get("allow") is False, f"Expected 403: {status} {res}"
    print(f"   PASS (403): {res['decision']['reason']}")

    print("\n5. Least-Privilege Read-Only Call (list_pods & propose_fix)")
    status, res = request(
        "POST",
        "/mcp",
        {"jsonrpc": "2.0", "id": 3, "method": "tools/call", "params": {"name": "propose_fix", "arguments": {"pod": "starling-ex-0", "namespace": "starling-ex-demo"}}},
        token=readonly_token,
    )
    assert status == 200 and res.get("decision", {}).get("allow") is True, f"Expected 200: {status} {res}"
    print(f"   PASS (200): {res['result']['content'][0]['text']}")
    print(f"   Decision Record: {json.dumps(res['decision'])}")

    print("\nAll starling-ex GKE security checks passed!")


if __name__ == "__main__":
    main()
