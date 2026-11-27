# MCP server security and authorization patterns — CFP draft

Prepared: Friday, 27 November 2026, evening IST (Asia/Calcutta).
**Status:** draft only. Nothing has been submitted.

**Speaker:** Avinash Ravindra Patil, Founder and Principal Architect, Warble Cloud
**Target event:** AAIF Agentic AI Day / AAIF Pune Connect (https://luma.com/gb5bwpen)
**Form:** the same Google Form as `aaif-agentic-ai-day-form.md` (https://tinyurl.com/pufnpx45). The published 28 November agenda already looks full; treat this as a proposal for a later Pune Connect unless the organizers confirm a slot.
**Recommended form answers:** Technical Talk (30 minutes) as the primary submission; Intermediate; no live demo (projector or HDMI only, no GPU). A 15-minute lightning cut is included below if the organizers prefer that length. Practitioner audience; technical depth, not a product pitch.

This draft must not be confused with, or substituted for, the already-written observability submission in `aaif-agentic-ai-day-form.md` ("Trace the Tool Call…"). Do not merge the two abstracts.

---

## Why this is a different talk

| Existing talk | What it is about | How this draft stays clear of it |
|---|---|---|
| AGNTCon 1379860, "Policy Outside the Model: Deterministic Authorization for LLM Agents' MCP Tool Calls with OPA" | An OPA/Rego MCP gateway: request path, signed policy bundles, fail-closed decisions, Dex identity. | This talk is a **server threat model and the MCP Authorization specification**, not a walkthrough of that gateway. OPA is mentioned once, as related CI/local work, not as the architecture being presented. |
| AAIF form draft, "Trace the Tool Call: Observability and Inference Telemetry for MCP Agents with OpenTelemetry" | Per-call traces, tokens, latency, OpenTelemetry GenAI conventions. | This talk is about **authorization and abuse**, not telemetry. Decision records appear here only as audit evidence, not as an observability signal. No OpenTelemetry, no inference metrics. |
| Scheduled 28 Nov: "Sandboxing AI Agents on Docker and Kubernetes" (Avinash Singh, Red Hat) | Process and runtime isolation. | This talk does not cover sandboxes, containers, Podman, or Kubernetes isolation. The opening contrast is deliberate: isolation is necessary, and it is not the same as tool authorization. |
| Scheduled 28 Nov: "Rootless and Ready…" (Podman/ADK), "Sementic Routing through vLLM-sr", FDE, GraphRAG | Adjacent but different topics. | None of those subjects appear here. vLLM is not named. |

**Spec basis (checked 27 Nov 2026):** MCP Authorization and Security Considerations, specification revision 2026-07-28, plus Security Best Practices and the Tools page. Authorization is optional. When an HTTP transport supports it, the MCP server is an OAuth 2.1 resource server; clients discover the authorization server through OAuth 2.0 Protected Resource Metadata (RFC 9728), use PKCE with S256, and include a resource indicator (RFC 8707). Token passthrough is forbidden. Confused-deputy guidance applies to MCP proxy servers that use a static client ID toward a third-party authorization server. Dynamic Client Registration is deprecated as of 2026-07-28 (Client ID Metadata Documents are preferred); the confused-deputy risk still applies to proxies that support DCR. Tool annotations such as `readOnlyHint` are hints, not enforcement, unless they come from a trusted server.

**Grounded facts used, and no further:** `warble-policy-engine` is a private Apache-2.0 OPA-based MCP gateway proven in CI and locally, not on a live cluster — it is not named or linked here. Per-call credit metering for an MCP server runs on GKE. The June 2026 AAIF talk "Starling: Building a Pay-as-you-go MCP Server for Live Kubernetes Ops" (https://youtu.be/FBX6D890ipc) keeps the Starling name. warble-flock Kubernetes agent tools are read-only by default and propose fixes. Redacted decision records carry a decision ID, input hash, policy path and bundle revision.

**Kept out:** invented metrics; "in production" claims beyond the GKE metering fact; FRAKMA, Avirka, Reflexion and Starling-EX; any cloud other than GKE; calling Warble work a CNCF project; agent counts; the private repo URL.

---

## Title options (pick one)

**Option 1 — preferred** (79 characters)

```
A Threat Model for MCP Servers: Tool Poisoning, Confused Deputies and OAuth 2.1
```

**Option 2** (76 characters)

```
Least Privilege at the Tool Boundary: Authorization Patterns for MCP Servers
```

---

## Elevator pitch (1–2 sentences)

MCP authorization is optional in the protocol, but once an HTTP MCP server is protected it is an OAuth 2.1 resource server, not a passthrough for whatever token the client already holds. This session gives practitioners a threat model for that server — tool poisoning, prompt injection through tool output, confused-deputy and token-passthrough failures, and over-broad scopes — and the authorization patterns the current MCP specification already requires or recommends.

---

## Abstract — Technical Talk, 30 minutes (250 words)

Paste this as the form's Session Abstract if the session type is Technical Talk (30 minutes).

```
When an agent talks to an MCP server, process isolation is not the same as tool authorization. What matters is which tools are exposed, how tokens are bound, and what the model treats as instructions in tool descriptions or results.

This session is a threat model grounded in the MCP Authorization specification (revision 2026-07-28). Authorization is optional. On HTTP, a protected MCP server is an OAuth 2.1 resource server. Clients use Protected Resource Metadata (RFC 9728), PKCE S256, and a resource indicator (RFC 8707) to bind tokens to that server. Token passthrough is forbidden. A proxy that reuses a static client ID without per-client consent becomes a confused deputy. Omnibus scopes enlarge a leak; a scope claim does not authorize a specific tool call.

Tool names, descriptions, schemas and annotations are model-readable text. A poisoned definition can steer the agent, including toward another server's tools, without that tool ever running. readOnlyHint is a hint, not enforcement. Prompt injection can arrive in tool output.

Expose fewer tools and default them to read-only, proposing fixes, as the speaker's open-source warble-flock tools already do. Bind tokens to the server, use narrow scopes, and keep a redacted decision record (decision ID, input hash, policy path, bundle revision). Per-call credit metering for an MCP server, presented as Starling at AAIF in June 2026, runs on GKE today. Related work in an Apache-2.0, OPA-based MCP gateway is proven in CI and locally, not on a live cluster. Attendees leave with reusable patterns, not a product pitch.
```

---

## Short version — Lightning Talk, 15 minutes (96 words)

Paste this as the form's Session Abstract if the session type is Lightning Talk (15 minutes).

```
MCP servers sit on a security boundary: they expose tools to models and, on HTTP, may act as OAuth 2.1 resource servers. This 15-minute talk covers the MCP specification's threat model (revision 2026-07-28): untrusted tool definitions and results, including tool poisoning and prompt injection via output; forbidden token passthrough; confused-deputy proxies; and over-broad scopes. Patterns: fewer tools, read-only defaults that propose fixes, audience-bound tokens, narrow scopes, and a redacted decision record (decision ID, input hash, policy path, bundle revision) for audit. Related gateway work is proven in CI and locally, not yet on a live cluster.
```

---

## Key takeaways

1. Treat tool definitions and tool results as untrusted. Names, descriptions, schemas and annotations can poison the model, including toward another server's tools; output can carry prompt injection. `readOnlyHint` is a hint, not a control, unless it comes from a server you already trust.

2. Follow the MCP Authorization specification: when HTTP authorization is enabled, the MCP server is an OAuth 2.1 resource server. Bind tokens to that server with a resource indicator (RFC 8707), never pass the client's token upstream, and obtain per-client consent if you proxy a third-party API — otherwise you are a confused deputy. Prefer narrow scopes over omnibus ones, and still authorize the specific tool call on the server.

3. Reduce what a compromised or confused agent can do: expose the fewest tools, default them to read-only and to proposing fixes, keep a human in the loop for sensitive calls, and record each decision in a redacted audit record (decision ID, input hash, policy path, bundle revision).

---

## Suggested 30-minute shape

- Opening contrast: isolation of the agent process is not the same as authorizing a tool call (2–3 min).
- OAuth 2.1 on HTTP MCP: resource server role, RFC 9728, PKCE S256, RFC 8707 audience binding, no token passthrough, confused deputy, scope minimization (10–12 min).
- Untrusted tool I/O: poisoning, annotation hints, output injection, human in the loop (6–7 min).
- Patterns: least-privilege exposure, read-only defaults, redacted decision records, and an honest line on what has actually been run (5–6 min).
- Questions (remaining time).

The 15-minute cut keeps the threat checklist, the three takeaways, and one honesty line. It drops the longer RFC walkthrough.

**Live demo:** No. The related gateway is not on a live cluster, and a threat-model talk does not need a live exploit or a GPU.

**Special requirements (form Q17, if used):** A projector or HDMI output is enough. No GPU.

**Private repo:** do not link `warbletech/warble-policy-engine` until it is public. The abstracts refer to it only as "an Apache-2.0, OPA-based MCP gateway".
