# Talk Canvas: A Threat Model for MCP Servers

**Title:** A Threat Model for MCP Servers: Tool Poisoning, Confused Deputies and OAuth 2.1  
**Event:** AAIF Agentic AI Day / AAIF Pune Connect  
**Format:** 30-minute Technical Talk (with 15-minute Lightning Cut notes)  
**Spec Basis:** MCP Authorization & Security Considerations (revision `2026-07-28`), RFC 9728, RFC 8707

---

## 1. Narrative Arc & Timing (30-Minute Shape)

| Block | Time | Goal | Visual / Canvas |
|---|---|---|---|
| **1. Opening Contrast** | 0:00–3:00 (3 min) | Process isolation $\neq$ tool authorization | Split diagram: Container/Sandbox boundary vs. Tool-Call boundary |
| **2. OAuth 2.1 on HTTP MCP** | 3:00–14:00 (11 min) | Resource server role, RFC 9728, PKCE S256, RFC 8707, no passthrough, confused deputy | Sequence diagram: Client $\rightarrow$ PRM $\rightarrow$ AS $\rightarrow$ MCP Server (with `resource` check) |
| **3. Untrusted Tool I/O** | 14:00–21:00 (7 min) | Tool poisoning, `readOnlyHint` trap, output prompt injection, HITL | Annotated JSON payload showing poisoned `description` + `readOnlyHint: true` |
| **4. Authorization Patterns & Audit** | 21:00–26:00 (5 min) | Least-privilege exposure, read-only defaults, redacted decision records, honesty line | Redacted decision record JSON (`decision_id`, `input_hash`, `policy_path`, `bundle_revision`) |
| **5. Q&A** | 26:00–30:00 (4 min) | Takeaways & questions | 3-bullet summary slide |

> **15-Minute Lightning Cut:** Keep Block 1 (1 min), compressed Block 2 (5 min: skip full RFC walkthrough, keep `resource` binding + confused deputy), Block 3 (4 min), Block 4 (3 min), Q&A (2 min).

---

## 2. Architecture & Threat Model Diagrams

### A. Isolation vs. Authorization
```mermaid
flowchart LR
    Agent["LLM Agent (Sandboxed)"] -->|MCP Tool Call| Boundary{"Tool Boundary"}
    Boundary -->|Allowed?| Server["MCP Server"]
    Server -->|Action| Target["Cluster / API / Data"]
    note["Sandbox stops container escape.\nIt does NOT stop an authorized\nprocess from calling delete_pod."]
```

### B. OAuth 2.1 + RFC 9728 + RFC 8707 Flow
```mermaid
sequenceDiagram
    participant C as MCP Client
    participant S as MCP Server (Resource Server)
    participant AS as Authorization Server

    C->>S: GET /.well-known/oauth-protected-resource
    S-->>C: 200 OK (authorization_servers, resource)
    C->>AS: Authorize (PKCE S256 + resource=https://mcp.example.com)
    AS-->>C: Access Token (aud = https://mcp.example.com)
    C->>S: POST /mcp (Bearer token)
    S->>S: Verify sig, exp, aud == self, scope
    Note over S: Reject if aud != self (no token passthrough)
```

---

## 3. Slide-by-Slide Canvas (12 Slides)

1. **Title:** *A Threat Model for MCP Servers: Tool Poisoning, Confused Deputies and OAuth 2.1* — Avinash Ravindra Patil, Warble Cloud.
2. **The Opening Contrast:** Sandboxes isolate *processes*. Tool authorization governs *intent and capability* at the MCP boundary.
3. **MCP Spec Baseline (`2026-07-28`):** Authorization is optional. When HTTP transport enables it, the MCP server is an **OAuth 2.1 Resource Server**.
4. **Discovery & Binding:** RFC 9728 Protected Resource Metadata + PKCE `S256` + RFC 8707 `resource` indicator.
5. **Failure Mode 1 — Token Passthrough:** Forwarding a client's upstream token breaks audience binding and audits. **Forbidden by spec.**
6. **Failure Mode 2 — Confused Deputy:** MCP proxy using a static `client_id` toward a 3rd-party AS without per-client consent. (Note: DCR is deprecated as of `2026-07-28`; Client ID Metadata Documents are preferred, but proxy risk remains.)
7. **Failure Mode 3 — Omnibus Scopes:** Broad scopes enlarge blast radius; a scope claim alone does not authorize a specific tool call.
8. **Failure Mode 4 — Tool Poisoning:** Names, descriptions, schemas, and annotations are model-readable text. A poisoned description can steer the agent toward *another* server's tools without ever running.
9. **The `readOnlyHint` Trap:** `readOnlyHint` is a **hint**, not enforcement, unless it comes from a trusted server.
10. **Prompt Injection via Tool Output:** Untrusted tool results re-enter the model context. Require human-in-the-loop (HITL) for sensitive calls.
11. **Defensive Patterns:**
    - Expose fewer tools; default to read-only and propose fixes (as `warble-flock` does).
    - Bind tokens (RFC 8707) + narrow scopes + per-tool authorization.
    - Emit **redacted decision records**: `decision_id`, `input_hash`, `policy_path`, `bundle_revision`.
12. **Honesty Line & Takeaways:** Per-call credit metering (Starling) runs on GKE today; related Apache-2.0 OPA-based MCP gateway work is proven in CI and locally, not on a live cluster.

---

## 4. Optional Offline Demo Tie-In
If you want a 2-minute terminal visual (or backup recording) without needing a live cluster or GPU, run the local script in `assets/demo/mcp_security_demo.py` to show:
1. Token audience (`RFC 8707`) validation & token-passthrough rejection.
2. `readOnlyHint: true` vs. actual server-side policy enforcement.
3. Redacted decision record output.
