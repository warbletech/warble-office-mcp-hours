# MCP Features We Delivered & Used Internally

**Occasion:** Model Context Protocol turns 2 (announced November 2024 → November 2026)  
**Org:** Warble Cloud / WarbleTech  
**Repo:** [`warble-office-mcp-hours`](https://github.com/warbletech/warble-office-mcp-hours)

This note lists MCP capabilities Warble shipped, dogfooded, or proved in CI — with an honesty line on what runs in production GKE today versus what is local/CI-proven.

---

## 1. Starling EX — Kubernetes operator MCP endpoint

Shipped in [`starling-ex`](./../starling-ex/) (also tracked at `warbletech/starling-ex`):

| Feature | Status | Notes |
|---|---|---|
| Streamable HTTP `/mcp` (official Go SDK, JSON, stateless) | Delivered | Opt-in via `operator.mcp.enabled` |
| Protocol `2026-07-28` + older negotiation | Delivered | Accepts `2025-11-25`, `2025-06-18`, `2025-03-26`, `2024-11-05` |
| Read tools: `list_helm_releases`, `describe_helm_release`, `helm_release_history` | Delivered | `readOnlyHint` annotated |
| Write tool: `patch_deployment_image` | Delivered | Only with `--mcp-write-tools` |
| **Shadow Mode** (default on) | Delivered / used internally | Blocks writes before K8s API; audits `mcp.write.blocked` |
| **OPA Data API write gate** (fail-closed) | Delivered / used internally | Same decision contract as `warble-policy-engine` mcp-gateway |
| StarlingAPIKey bearer auth + per-key rate limits | Delivered | Shared with Alertmanager webhook path |
| OTel spans (`mcp.<method>`, `tool.<name>`) + W3C `traceparent` | Delivered | `_meta.trace_id` on tool results |
| Redacted audit events | Delivered | No bearer token / raw args in `mcp.write.*` events |
| MCP validation in CI (`scripts/mcp-validate.sh`) | Delivered | Conformance + local testserver without a cluster |

**Honesty line:** Per-call credit metering concepts and OPA gateway policy are proven in CI and local stacks. Live GKE demos for the Office Hours threat-model talk use the reference `starling-ex` HTTP server under `assets/demo/`.

---

## 2. Authorization & threat-model patterns (talk + demos)

From the AAIF Pune Connect talk materials in this repo:

- MCP server as **OAuth 2.1 Resource Server** when HTTP auth is enabled
- **RFC 9728** Protected Resource Metadata discovery
- **RFC 8707** resource/audience binding — reject token passthrough
- Confused-deputy awareness for MCP proxies (DCR deprecated; Client ID Metadata Documents preferred)
- Treat tool names, descriptions, schemas, and `readOnlyHint` as **untrusted model-readable text**
- Default to **fewest tools**, read-only / `propose_fix`, HITL for mutations
- Emit **redacted decision records** (`decision_id`, `input_hash`, `policy_path`, `bundle_revision`)

Offline demos: `assets/demo/mcp_security_demo.py`, asciinema casts, and `assets/demo/player.html`.

---

## 3. Warble Army — public MCP surface

Already public under the WarbleTech org:

| Project | Role |
|---|---|
| [`starling`](https://github.com/warbletech/starling) | MCP server for Kubernetes ops — scan manifests, read live clusters, remediate |
| [`heron-ops`](https://github.com/warbletech/heron-ops) | Kubernetes MCP server for live cluster state |
| [`shrikeops`](https://github.com/warbletech/shrikeops) | Helm safety gate (Pluto, Polaris, kube-score, OPA, OSV) |
| [`warble-army`](https://github.com/warbletech/warble-army) | Umbrella for Kubernetes agents + MCP |

---

## 4. Internal platform use

| Capability | Where it shows up |
|---|---|
| MCP credit metering (`$1 = 50` credits) | SaaS marketplace / Starling credit packs (internal portal work) |
| `warble.mcp.guardrails` / `warble.gateway.mcp` OPA packages | Policy engine + Starling EX write gate contract |
| Agent harnesses calling `/mcp` | Claude Code, Cursor, Reflexion against scoped tools |
| Office Hours demos every Saturday | Community recordings → [@Warble-Tech](https://www.youtube.com/@Warble-Tech) |

---

## 5. Roadmap still open (not claimed as shipped)

From Starling EX roadmap (public intent, not a promise of dates):

- Public `pkg/` APIs for audit backends and MCP tools
- External `StarlingMCPToolProvider`
- Per-key tool/namespace allow-lists
- Dry-run for write tools; MCP tools for StarlingFunctions and alerts
- MCP resources and prompts; richer OTel metrics
- Full MCP OAuth 2.1 on the operator + tool calls checked against Kubernetes RBAC

---

## Links

- Deck (HTML): [`assets/presentation.html`](./presentation.html)
- Deck (PDF): [`assets/presentation.pdf`](./presentation.pdf)
- MCP operator docs: [`starling-ex/docs/mcp.md`](../starling-ex/docs/mcp.md)
- Community Office Hours: https://github.com/warbletech/community/tree/main/office-hours
