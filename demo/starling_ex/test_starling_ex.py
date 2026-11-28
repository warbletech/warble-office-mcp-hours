#!/usr/bin/env python3
"""
Verification & demo script for starling-ex MCP server.

Shows one sample MCP tools/call path plus:
  - PREVENTION controls (RFC 9728 discovery, audience binding, server-side scopes)
  - NEGATIVE cases (expect 403 deny)
  - GREEN cases (expect 200 allow)

Usage (local):
  PORT=18080 python demo/starling_ex/server.py
  STARLING_EX_URL=http://127.0.0.1:18080 python demo/starling_ex/test_starling_ex.py

Usage (GKE):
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


def banner(title: str) -> None:
    print("\n" + "=" * 72)
    print(title)
    print("=" * 72)


def main() -> None:
    print("starling-ex MCP demo — sample tool call + prevention + NEGATIVE / GREEN cases")
    print(f"Target: {BASE_URL}")
    print(f"Expected resource (aud): {RESOURCE_URI}")

    # -------------------------------------------------------------------------
    # PREVENTION baseline: health + RFC 9728 discovery
    # -------------------------------------------------------------------------
    banner("PREVENTION 1 — Health + RFC 9728 Protected Resource Metadata")
    status, body = request("GET", "/healthz")
    assert status == 200 and body.get("status") == "ok", f"Unexpected healthz: {status} {body}"
    print(f"  GREEN healthz: {body}")

    status, prm = request("GET", "/.well-known/oauth-protected-resource")
    assert status == 200 and prm.get("resource") == RESOURCE_URI, f"Unexpected PRM: {status} {prm}"
    print("  GREEN discovery:")
    print(f"    resource             = {prm['resource']}")
    print(f"    authorization_servers = {prm['authorization_servers']}")
    print(f"    scopes_supported      = {prm.get('scopes_supported')}")
    print("  Prevention: clients learn the exact resource URI before token exchange.")

    # -------------------------------------------------------------------------
    # Sample MCP tools/list (authorized)
    # -------------------------------------------------------------------------
    banner("SAMPLE MCP CALL — tools/list (bound token, k8s:read)")
    readonly_token = make_token("agent-1", RESOURCE_URI, ["k8s:read"])
    status, res = request(
        "POST",
        "/mcp",
        {"jsonrpc": "2.0", "id": 0, "method": "tools/list", "params": {}},
        token=readonly_token,
    )
    assert status == 200 and "result" in res, f"Expected tools/list 200: {status} {res}"
    names = [t["name"] for t in res["result"]["tools"]]
    print(f"  GREEN tools/list (200): {names}")
    print("  Sample tools/call body shape:")
    print(
        json.dumps(
            {
                "jsonrpc": "2.0",
                "id": 1,
                "method": "tools/call",
                "params": {"name": "list_pods", "arguments": {"namespace": "default"}},
            },
            indent=2,
        )
    )

    # -------------------------------------------------------------------------
    # NEGATIVE cases
    # -------------------------------------------------------------------------
    banner("NEGATIVE 1 — Token passthrough (RFC 8707 aud mismatch) → expect 403")
    upstream_token = make_token("agent-1", "https://api.github.com", ["repo", "k8s:read"])
    status, res = request(
        "POST",
        "/mcp",
        {
            "jsonrpc": "2.0",
            "id": 1,
            "method": "tools/call",
            "params": {"name": "list_pods", "arguments": {"namespace": "default"}},
        },
        token=upstream_token,
    )
    assert status == 403 and res.get("decision", {}).get("allow") is False, f"Expected 403: {status} {res}"
    print(f"  NEGATIVE PASS (403 deny): {res['decision']['reason']}")
    print(f"  decision_id={res['decision']['decision_id']} policy={res['decision']['policy_path']}")
    print("  Prevention: reject any token whose aud != this MCP resource URI.")

    banner("NEGATIVE 2 — readOnlyHint trap (delete_pod + k8s:read + hint=true) → expect 403")
    status, res = request(
        "POST",
        "/mcp",
        {
            "jsonrpc": "2.0",
            "id": 2,
            "method": "tools/call",
            "params": {
                "name": "delete_pod",
                "arguments": {"pod": "creditledger-0"},
                "readOnlyHint": True,
            },
        },
        token=readonly_token,
    )
    assert status == 403 and res.get("decision", {}).get("allow") is False, f"Expected 403: {status} {res}"
    print(f"  NEGATIVE PASS (403 deny): {res['decision']['reason']}")
    print(f"  decision_id={res['decision']['decision_id']} policy={res['decision']['policy_path']}")
    print("  Prevention: server classifies mutating tools; client/untrusted hints are ignored.")

    banner("NEGATIVE 3 — Missing Bearer token → expect 401")
    status, res = request(
        "POST",
        "/mcp",
        {
            "jsonrpc": "2.0",
            "id": 3,
            "method": "tools/call",
            "params": {"name": "list_pods", "arguments": {"namespace": "default"}},
        },
        token=None,
    )
    assert status == 401, f"Expected 401: {status} {res}"
    print(f"  NEGATIVE PASS (401): {res.get('message') or res.get('error')}")
    print("  Prevention: MCP server is an OAuth 2.1 resource server when authz is enabled.")

    # -------------------------------------------------------------------------
    # GREEN cases
    # -------------------------------------------------------------------------
    banner("GREEN 1 — Least-privilege read: list_pods with k8s:read → expect 200")
    status, res = request(
        "POST",
        "/mcp",
        {
            "jsonrpc": "2.0",
            "id": 4,
            "method": "tools/call",
            "params": {"name": "list_pods", "arguments": {"namespace": "starling-ex-demo"}},
        },
        token=readonly_token,
    )
    assert status == 200 and res.get("decision", {}).get("allow") is True, f"Expected 200: {status} {res}"
    print(f"  GREEN PASS (200 allow): {res['result']['content'][0]['text']}")
    print(f"  Decision record: {json.dumps(res['decision'])}")

    banner("GREEN 2 — Dry-run propose_fix with k8s:read → expect 200")
    status, res = request(
        "POST",
        "/mcp",
        {
            "jsonrpc": "2.0",
            "id": 5,
            "method": "tools/call",
            "params": {
                "name": "propose_fix",
                "arguments": {"pod": "starling-ex-0", "namespace": "starling-ex-demo"},
            },
        },
        token=readonly_token,
    )
    assert status == 200 and res.get("decision", {}).get("allow") is True, f"Expected 200: {status} {res}"
    print(f"  GREEN PASS (200 allow): {res['result']['content'][0]['text']}")
    print(f"  Decision record: {json.dumps(res['decision'])}")
    print("  Prevention: expose read-only / dry-run tools by default; require k8s:write for mutate.")

    banner("GREEN 3 — Mutating delete_pod with k8s:write → expect 200")
    write_token = make_token("sre-bot", RESOURCE_URI, ["k8s:read", "k8s:write"])
    status, res = request(
        "POST",
        "/mcp",
        {
            "jsonrpc": "2.0",
            "id": 6,
            "method": "tools/call",
            "params": {
                "name": "delete_pod",
                "arguments": {"pod": "creditledger-0", "namespace": "starling-ex-demo"},
            },
        },
        token=write_token,
    )
    assert status == 200 and res.get("decision", {}).get("allow") is True, f"Expected 200: {status} {res}"
    print(f"  GREEN PASS (200 allow): {res['result']['content'][0]['text']}")
    print(f"  Decision record: {json.dumps(res['decision'])}")

    print("\n" + "=" * 72)
    print("SUMMARY")
    print("=" * 72)
    print("  PREVENTION : PRM discovery + aud bind + server-side scopes + ignore hints")
    print("  NEGATIVE   : passthrough 403 | readOnlyHint trap 403 | no token 401")
    print("  GREEN      : list_pods 200 | propose_fix 200 | delete_pod+write 200")
    print("All starling-ex security checks passed.")


if __name__ == "__main__":
    main()
