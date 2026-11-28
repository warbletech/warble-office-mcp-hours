# Pitch — A Threat Model for MCP Servers

**Talk:** A Threat Model for MCP Servers: Tool Poisoning, Confused Deputies and OAuth 2.1  
**Speaker:** Avinash Ravindra Patil, Founder & Principal Architect, Warble Cloud  
**Event:** AAIF Agentic AI Day / AAIF Pune Connect  
**Spec:** MCP Authorization & Security Considerations (revision `2026-07-28`), RFC 9728, RFC 8707

---

## One-liner

This deck is a **threat model for MCP servers**: when an agent can call tools, sandboxing is not enough — you still need OAuth-bound, least-privilege authorization at the tool boundary.

## 30-second elevator

MCP authorization is optional in the protocol. Once an HTTP MCP server turns it on, that server is an **OAuth 2.1 resource server**, not a place to forward whatever token the client already holds. The deck walks practitioners through the real failure modes — **token passthrough, confused deputy, omnibus scopes, tool poisoning, and the `readOnlyHint` trap** — then shows the patterns the MCP Authorization spec already asks for: RFC 9728 discovery, RFC 8707 audience binding, narrow scopes, server-side enforcement, and redacted decision records. We close with a live/recorded `starling-ex` demo: **NEGATIVE 403s and GREEN 200s** on the same `tools/call` path.

## Stage open

> Sandboxes stop container escape. They do not stop an authorized process from calling `delete_pod`. This talk is about that second boundary — the MCP tool call — grounded in the 2026-07-28 Authorization spec, not a product walkthrough.

## Deck story

| Act | What the slides argue |
|---|---|
| **Open** | Isolation ≠ authorization |
| **Spec** | Protected HTTP MCP = OAuth 2.1 RS + PRM + PKCE + `resource`/`aud` |
| **Failures** | Passthrough, confused deputy, broad scopes, poisoned tool text, hint ≠ policy |
| **Defense** | Fewer tools, read-only/propose defaults, per-tool authz, redacted audit |
| **Proof** | Demo: deny bad tokens/hints, allow least-privilege reads |

## Audience takeaway

Leave with reusable patterns: **bind the token to this MCP URI, ignore untrusted hints, authorize each tool server-side, and keep an auditable decision record** — without turning the talk into a vendor pitch.

---

## Demo artifacts

| Path | Purpose |
|---|---|
| `demo/videos/starling_ex_demo.mp4` | Primary ~18s talk demo (PREVENTION / NEGATIVE / GREEN) |
| `demo/videos/mcp_security_demo.mp4` | Offline policy-engine backup |
| `demo/starling_ex_demo.cast` | Asciinema source for the primary demo |
| `demo/DEMO_RUNBOOK.md` | Speaker case matrix and narration |
| `demo/player.html` | Browser cast player |

```powershell
python -m http.server 8000
# Deck:  http://localhost:8000/presentation.html
# Cast:  http://localhost:8000/demo/player.html
# Video: http://localhost:8000/demo/videos/starling_ex_demo.mp4
```
