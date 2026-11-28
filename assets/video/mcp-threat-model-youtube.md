# YouTube package — MCP 2026-07-28 + Threat Model

**Published:** https://youtu.be/ETqilm6R_hY  
**Studio channel:** TechVox By Warble Engineering · https://studio.youtube.com/channel/UCef5S4WvybuD5lpoEOad8PQ  
**Visibility:** Public · Published 29 Nov 2026  
**File:** `mcp-threat-model.mp4` (~1m 26s)  
**Look:** Faceless Warble podcast template (`Downloads/YT/warble-ep1-youtube.mp4`)  
**Sources:** [MCP 2026-07-28 changelog](https://modelcontextprotocol.io/specification/2026-07-28/changelog) · `assets/presentation.html`

## Title

```
MCP 2026-07-28: Stateless Protocol, Discover & Threat Model | Warble Office Hours
```

## Description

```
Model Context Protocol revision 2026-07-28 — what changed, and how Warble threat-models the tool boundary.

What's new in MCP:
· Stateless — no sessions / initialize; version + capabilities in _meta
· server/discover — advertise versions, capabilities, identity
· subscriptions/listen — one long-lived change stream
· Multi round-trip requests (MRTR) + required resultType
· Tasks moved to official extension (io.modelcontextprotocol/tasks)
· DCR deprecated → Client ID Metadata Documents (CIMD)

Threat model (AAIF Pune deck):
· Process isolation ≠ tool authorization
· OAuth 2.1 Resource Server · RFC 9728 · PKCE S256 · RFC 8707 audience bind
· Token passthrough forbidden · untrusted readOnlyHint · propose_fix + decision records

Spec: https://modelcontextprotocol.io/specification/2026-07-28
Changelog: https://modelcontextprotocol.io/specification/2026-07-28/changelog
Open materials: https://github.com/warbletech/warble-office-mcp-hours

Office Hours — every Saturday, 7–8 PM IST
📅 https://warblecloud.com/community/office-hours/warble-office-hours.ics
🎙️ Discord: https://discord.gg/kAfR57mVDX

#MCP #ModelContextProtocol #OAuth #Kubernetes #AIOps #WarbleCloud #OfficeHours #OpenSource
```

## Tags

```
mcp, model context protocol, 2026-07-28, server discover, streamable http, oauth 2.1, threat model, tool poisoning, warble cloud, office hours
```
