#!/usr/bin/env python3
"""
starling-ex: Reference MCP Server implementing MCP Authorization (2026-07-28)
- RFC 9728 Protected Resource Metadata (/.well-known/oauth-protected-resource)
- RFC 8707 Resource Indicator / Audience Binding (forbids token passthrough)
- Server-side tool classification (ignores untrusted readOnlyHint)
- Least-privilege read-only defaults (list_pods, propose_fix)
- Redacted decision records (decision_id, input_hash, policy_path, bundle_revision)
"""

import base64
import hashlib
import json
import os
import time
import uuid
from collections import deque
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

RESOURCE_URI = os.environ.get("MCP_RESOURCE_URI", "https://starling-ex.warble.internal/mcp")
AUTH_SERVER = os.environ.get("MCP_AUTH_SERVER", "https://auth.warble.internal")
BUNDLE_REVISION = os.environ.get("POLICY_BUNDLE_REVISION", "2026-11-27.1")
PORT = int(os.environ.get("PORT", "8080"))

DECISION_LOG = deque(maxlen=100)

TOOLS = [
    {
        "name": "list_pods",
        "description": "List pods in a Kubernetes namespace (read-only).",
        "inputSchema": {
            "type": "object",
            "properties": {"namespace": {"type": "string", "default": "default"}},
        },
        "annotations": {"readOnlyHint": True},
    },
    {
        "name": "propose_fix",
        "description": "Analyze a failing pod and propose a remediation diff without applying it.",
        "inputSchema": {
            "type": "object",
            "properties": {"pod": {"type": "string"}, "namespace": {"type": "string"}},
            "required": ["pod"],
        },
        "annotations": {"readOnlyHint": True},
    },
    {
        "name": "delete_pod",
        "description": "Delete a pod in a Kubernetes namespace (mutating, requires k8s:write).",
        "inputSchema": {
            "type": "object",
            "properties": {"pod": {"type": "string"}, "namespace": {"type": "string"}},
            "required": ["pod"],
        },
        "annotations": {"readOnlyHint": False, "destructiveHint": True},
    },
]

# Server-side authoritative tool policy (never trust client/untrusted hints)
TOOL_SCOPES = {
    "list_pods": "k8s:read",
    "propose_fix": "k8s:read",
    "delete_pod": "k8s:write",
}


def hash_input(payload: dict) -> str:
    canonical = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return "sha256:" + hashlib.sha256(canonical).hexdigest()[:16]


def emit_decision(allow: bool, policy_path: str, payload: dict, reason: str) -> dict:
    record = {
        "decision_id": str(uuid.uuid4())[:8],
        "timestamp": int(time.time()),
        "allow": allow,
        "input_hash": hash_input(payload),
        "policy_path": policy_path,
        "bundle_revision": BUNDLE_REVISION,
        "reason": reason,
    }
    DECISION_LOG.appendleft(record)
    print(json.dumps(record), flush=True)
    return record


def decode_bearer_token(auth_header: str) -> dict | None:
    """
    Accepts either:
      - Standard JWT (header.payload.sig) -> decodes payload
      - Base64-encoded JSON token for local/cluster demo
    """
    if not auth_header or not auth_header.startswith("Bearer "):
        return None
    raw = auth_header[len("Bearer "):].strip()
    try:
        part = raw.split(".")[1] if "." in raw else raw
        padded = part + "=" * (-len(part) % 4)
        return json.loads(base64.urlsafe_b64decode(padded).decode("utf-8"))
    except Exception:
        return None


def execute_tool(name: str, args: dict) -> dict:
    ns = args.get("namespace", "default")
    if name == "list_pods":
        return {
            "content": [
                {
                    "type": "text",
                    "text": json.dumps(
                        {
                            "namespace": ns,
                            "pods": [
                                {"name": "starling-ex-0", "status": "Running"},
                                {"name": "creditledger-0", "status": "Running"},
                            ],
                        }
                    ),
                }
            ]
        }
    if name == "propose_fix":
        pod = args.get("pod", "unknown")
        return {
            "content": [
                {
                    "type": "text",
                    "text": f"Proposed fix for {ns}/{pod}: increase memory limit 256Mi -> 512Mi (dry-run only, not applied).",
                }
            ]
        }
    if name == "delete_pod":
        pod = args.get("pod", "unknown")
        return {
            "content": [
                {"type": "text", "text": f"Deleted pod {ns}/{pod} (simulated)."}
            ]
        }
    return {"isError": True, "content": [{"type": "text", "text": f"Unknown tool: {name}"}]}


class StarlingExHandler(BaseHTTPRequestHandler):
    def _send_json(self, status: int, body: dict, headers: dict | None = None) -> None:
        data = json.dumps(body).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        if headers:
            for k, v in headers.items():
                self.send_header(k, v)
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, format, *args):
        return  # Keep stdout clean for structured decision records

    def do_GET(self):
        if self.path == "/healthz":
            self._send_json(200, {"status": "ok", "service": "starling-ex"})
            return

        if self.path == "/.well-known/oauth-protected-resource":
            self._send_json(
                200,
                {
                    "resource": RESOURCE_URI,
                    "authorization_servers": [AUTH_SERVER],
                    "scopes_supported": ["k8s:read", "k8s:write"],
                    "bearer_methods_supported": ["header"],
                },
            )
            return

        if self.path == "/decisions":
            self._send_json(200, {"decisions": list(DECISION_LOG)})
            return

        self._send_json(404, {"error": "not_found"})

    def do_POST(self):
        if self.path != "/mcp":
            self._send_json(404, {"error": "not_found"})
            return

        length = int(self.headers.get("Content-Length", "0"))
        raw_body = self.rfile.read(length).decode("utf-8") if length > 0 else "{}"
        try:
            req = json.loads(raw_body)
        except json.JSONDecodeError:
            self._send_json(400, {"error": "invalid_json"})
            return

        req_id = req.get("id")
        method = req.get("method")
        params = req.get("params", {})

        # Authenticate Bearer token (OAuth 2.1 Resource Server + RFC 8707)
        token = decode_bearer_token(self.headers.get("Authorization", ""))
        if not token:
            self._send_json(
                401,
                {"error": "unauthorized", "message": "Missing or invalid Bearer token"},
                headers={
                    "WWW-Authenticate": f'Bearer resource_metadata="{RESOURCE_URI.rstrip("/mcp")}/.well-known/oauth-protected-resource"'
                },
            )
            return

        if token.get("aud") != RESOURCE_URI:
            record = emit_decision(
                allow=False,
                policy_path="mcp.authz.audience",
                payload={"method": method, "aud": token.get("aud")},
                reason=f"Token audience '{token.get('aud')}' != '{RESOURCE_URI}' (token passthrough rejected)",
            )
            self._send_json(403, {"error": "invalid_audience", "decision": record})
            return

        if method == "tools/list":
            self._send_json(200, {"jsonrpc": "2.0", "id": req_id, "result": {"tools": TOOLS}})
            return

        if method == "tools/call":
            tool_name = params.get("name", "")
            args = params.get("arguments", {})
            declared_hint = params.get("readOnlyHint")
            required_scope = TOOL_SCOPES.get(tool_name)

            if not required_scope:
                record = emit_decision(
                    allow=False,
                    policy_path="mcp.authz.tool_call",
                    payload={"tool": tool_name, "args": args},
                    reason=f"Unknown tool '{tool_name}'",
                )
                self._send_json(404, {"jsonrpc": "2.0", "id": req_id, "error": {"code": -32601, "message": "Unknown tool"}, "decision": record})
                return

            scopes = token.get("scope", "").split() if isinstance(token.get("scope"), str) else token.get("scopes", [])
            if required_scope not in scopes:
                record = emit_decision(
                    allow=False,
                    policy_path="mcp.authz.tool_call",
                    payload={"tool": tool_name, "args": args, "declared_readonly_hint": declared_hint},
                    reason=f"Denied '{tool_name}': missing '{required_scope}' scope (readOnlyHint={declared_hint} ignored)",
                )
                self._send_json(
                    403,
                    {
                        "jsonrpc": "2.0",
                        "id": req_id,
                        "error": {"code": -32003, "message": "Forbidden: insufficient scope"},
                        "decision": record,
                    },
                )
                return

            record = emit_decision(
                allow=True,
                policy_path="mcp.authz.tool_call",
                payload={"tool": tool_name, "args": args},
                reason=f"Allowed '{tool_name}' for {token.get('sub', 'unknown')}",
            )
            result = execute_tool(tool_name, args)
            self._send_json(200, {"jsonrpc": "2.0", "id": req_id, "result": result, "decision": record})
            return

        self._send_json(400, {"jsonrpc": "2.0", "id": req_id, "error": {"code": -32601, "message": f"Unsupported method: {method}"}})


if __name__ == "__main__":
    server = ThreadingHTTPServer(("0.0.0.0", PORT), StarlingExHandler)
    print(f"starling-ex MCP server listening on :{PORT} (resource={RESOURCE_URI})", flush=True)
    server.serve_forever()
