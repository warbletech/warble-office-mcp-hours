---
marp: true
theme: default
paginate: true
---

# A Threat Model for MCP Servers
## Tool Poisoning, Confused Deputies, and OAuth 2.1

**Avinash Ravindra Patil**
Founder & Principal Architect, Warble Cloud
AAIF Agentic AI Day / AAIF Pune Connect

---

## 1. The Opening Contrast

Process isolation **is not** the same as tool authorization.

```
[ Sandboxed LLM Agent ] ──(MCP Tool Call)──▶ { Tool Boundary } ──▶ [ GKE / API / Data ]
```

- A container or sandbox stops **container escape**.
- It does **not** stop an authorized process from calling `delete_pod` or exfiltrating secrets.
- What matters at the MCP boundary:
  1. Which tools are exposed
  2. How tokens are bound
  3. What the model treats as instructions in tool descriptions or results

---

## 2. MCP Authorization Spec Baseline (`2026-07-28`)

- Authorization is **optional** in the MCP protocol.
- When HTTP transport enables it, the MCP server is an **OAuth 2.1 Resource Server**.
- Key requirements:
  - **Discovery:** OAuth 2.0 Protected Resource Metadata (**RFC 9728**) at `/.well-known/oauth-protected-resource`
  - **PKCE:** `S256` required
  - **Audience Binding:** Resource Indicator (**RFC 8707**) binds tokens to the specific MCP server URI

---

## 3. OAuth 2.1 + RFC 9728 + RFC 8707 Flow

1. Client `GET /.well-known/oauth-protected-resource` on `starling-ex`
2. Server returns `resource` + `authorization_servers`
3. Client authenticates with Authorization Server using **PKCE `S256`** + `resource=https://starling-ex.warble.internal/mcp`
4. Server verifies signature, expiry, `aud == self`, and narrow `scope`

---

## 4. Failure Mode 1 — Token Passthrough

- **The anti-pattern:** Client holds an upstream token (e.g., `aud: https://api.github.com`) and forwards it to the MCP server.
- **Why it fails:** Breaks audience binding, breaks audit attribution, and widens blast radius.
- **Spec rule:** **Token passthrough is forbidden.**
- **In `starling-ex`:** Any token where `aud != resource` is rejected with `403 invalid_audience` and a redacted decision record.

---

## 5. Failure Mode 2 — Confused Deputy

- **The anti-pattern:** An MCP proxy server uses a static `client_id` toward a third-party Authorization Server without per-client consent.
- **Note on `2026-07-28`:** Dynamic Client Registration (DCR) is deprecated in favor of Client ID Metadata Documents, **but** the confused-deputy risk still applies to proxies.

---

## 6. Failure Mode 3 — Omnibus Scopes

- Broad scopes (e.g., `admin`, `*`) turn any token leak into a full-cluster compromise.
- A scope claim alone does **not** authorize a specific tool call.
- **Pattern:** Narrow scopes (`k8s:read` vs `k8s:write`) + per-tool server-side authorization.

---

## 7. Failure Mode 4 — Tool Poisoning & `readOnlyHint`

- Tool names, descriptions, schemas, and annotations are **model-readable text**.
- A poisoned description can steer the agent toward *another* server's tools without ever running.
- **`readOnlyHint` is a hint, not enforcement**, unless it comes from a server you already trust.
- **In `starling-ex`:** Even if a request claims `readOnlyHint: true`, `delete_pod` is denied without `k8s:write`.

---

## 8. Prompt Injection via Tool Output

- Untrusted tool results re-enter the model context.
- **Mitigation:**
  - Expose the **fewest** tools.
  - Default tools to **read-only** and **propose fixes** (`propose_fix`) instead of mutating state.
  - Require **Human-in-the-Loop (HITL)** for sensitive/mutating calls.

---

## 9. Redacted Decision Records

Every authorization decision emits a structured, redacted audit record:

```json
{
  "decision_id": "a1b2c3d4",
  "allow": false,
  "input_hash": "sha256:9f8e7d6c5b4a3210",
  "policy_path": "mcp.authz.tool_call",
  "bundle_revision": "2026-11-27.1",
  "reason": "Denied 'delete_pod': missing 'k8s:write' scope (readOnlyHint=True ignored)"
}
```

---

## 10. Demo: `starling-ex` & Offline Recordings

Recorded asciinema casts: `assets/demo/starling_ex_demo.cast` (HTTP + JSON-RPC) & `assets/demo/mcp_security_demo.cast` (local policy):

1. `GET /.well-known/oauth-protected-resource` $\rightarrow$ RFC 9728 metadata
2. `POST /mcp` with upstream `aud` $\rightarrow$ **403** Token passthrough rejected
3. `POST /mcp` `delete_pod` + `readOnlyHint: true` + `k8s:read` $\rightarrow$ **403** Denied
4. `POST /mcp` `propose_fix` + `k8s:read` $\rightarrow$ **200** Dry-run remediation + decision record

---

## 11. Key Takeaways

1. **Treat tool definitions and results as untrusted.** `readOnlyHint` is a hint, not a control.
2. **Follow MCP OAuth 2.1 (`2026-07-28`):** Bind tokens with RFC 8707, forbid passthrough, prevent confused deputies.
3. **Least privilege + audit:** Expose fewer tools, default to read-only (`propose_fix`), and emit redacted decision records.
