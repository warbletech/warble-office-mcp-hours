# Warble Office Hours — MCP Hours

Open materials for **Warble Cloud Office Hours** focused on the [Model Context Protocol](https://modelcontextprotocol.io) — including the AAIF Pune Connect threat-model talk, live demos, and the MCP features Warble has delivered and used internally as MCP turns 2.

**Org:** [warbletech](https://github.com/warbletech) · **Channel:** [TechVox By Warble Engineering](https://www.youtube.com/channel/UCef5S4WvybuD5lpoEOad8PQ)  
**Office Hours:** Saturdays 7:00–8:00 PM IST · [calendar](https://warblecloud.com/community/office-hours/warble-office-hours.ics) · [Discord](https://discord.gg/kAfR57mVDX)  
**License:** [Apache-2.0](./LICENSE)

---

## Watch

<table>
  <tr>
    <td align="center" width="50%">
      <a href="https://youtu.be/ETqilm6R_hY">
        <img src="https://img.youtube.com/vi/ETqilm6R_hY/hqdefault.jpg" alt="MCP 2026-07-28: Stateless Protocol, Discover & Threat Model" width="100%" />
      </a>
      <br />
      <a href="https://youtu.be/ETqilm6R_hY"><strong>MCP 2026-07-28 — Stateless Protocol, Discover &amp; Threat Model</strong></a>
      <br />
      <sub>1:27 · Spec changelog + tool-boundary threat model</sub>
    </td>
    <td align="center" width="50%">
      <a href="https://youtu.be/bKmnb7i1dwA">
        <img src="https://img.youtube.com/vi/bKmnb7i1dwA/hqdefault.jpg" alt="MCP Turns 2 — What Warble Shipped" width="100%" />
      </a>
      <br />
      <a href="https://youtu.be/bKmnb7i1dwA"><strong>MCP Turns 2 — What Warble Shipped (Office Hours)</strong></a>
      <br />
      <sub>0:49 · Anniversary explainer</sub>
    </td>
  </tr>
</table>

Packages: [`assets/video/mcp-threat-model-youtube.md`](./assets/video/mcp-threat-model-youtube.md) · [`assets/video/youtube.md`](./assets/video/youtube.md)

---

## What’s in this repo

| Path | Purpose |
|---|---|
| [`starling-ex/`](./starling-ex/) | Main product code — Kubernetes operator with `/mcp` (Helm tools, Shadow Mode, OPA write gate) |
| [`assets/PITCH.md`](./assets/PITCH.md) | One-liner, elevator, stage open, and deck story |
| [`assets/presentation.html`](./assets/presentation.html) | HTML slide deck (open in any browser; `F` for fullscreen) |
| [`assets/presentation.pdf`](./assets/presentation.pdf) | PDF export of the same deck |
| [`assets/presentation.md`](./assets/presentation.md) | Marp source |
| [`assets/mcp-features.md`](./assets/mcp-features.md) | **MCP @ 2 years** — features delivered & used internally |
| [`assets/talk-canvas.md`](./assets/talk-canvas.md) | Narrative arc, timing, diagrams |
| [`assets/mcp-security-cfp.md`](./assets/mcp-security-cfp.md) | CFP draft |
| [`assets/demo/`](./assets/demo/) | Offline policy demo, reference server, asciinema casts, player, MP4s |
| [`assets/demo/DEMO_RUNBOOK.md`](./assets/demo/DEMO_RUNBOOK.md) | Speaker script: sample `tools/call`, PREVENTION, NEGATIVE, GREEN |
| [`assets/k8s/`](./assets/k8s/) | GKE demo Deployment + Service |
| [`assets/video/`](./assets/video/) | YouTube packages + MP4s — [MCP 2026-07-28](https://youtu.be/ETqilm6R_hY) · [MCP Turns 2](https://youtu.be/bKmnb7i1dwA) |

**Talk:** *A Threat Model for MCP Servers: Tool Poisoning, Confused Deputies and OAuth 2.1*  
**Speaker:** Avinash Ravindra Patil, Founder & Principal Architect, Warble Cloud  
**Spec baseline:** MCP Authorization (`2026-07-28`), RFC 9728, RFC 8707

---

## Quick start

### Present the deck

```powershell
start assets/presentation.html

npx --yes @marp-team/marp-cli assets/presentation.md -o assets/presentation.html
npx --yes @marp-team/marp-cli assets/presentation.md --pdf -o assets/presentation.pdf --allow-local-files
```

### Play recorded demos

```powershell
python -m http.server 8000 --directory .
# Open http://localhost:8000/assets/demo/player.html
```

Demo MP4s (ready for talk / YouTube):

- `assets/demo/videos/starling_ex_demo.mp4` — primary talk demo
- `assets/demo/videos/mcp_security_demo.mp4` — offline backup

### Run the local security demo

```powershell
python assets/demo/mcp_security_demo.py
```

Speaker narration and the NEGATIVE / GREEN case matrix: [`assets/demo/DEMO_RUNBOOK.md`](./assets/demo/DEMO_RUNBOOK.md).

### Case map (what the cast shows)

| Kind | Case | Expected |
|---|---|---|
| PREVENTION | RFC 9728 PRM + audience bind + server-side scopes | Metadata + policy gates |
| NEGATIVE | Token passthrough (`aud` mismatch) | **403** |
| NEGATIVE | `delete_pod` + `readOnlyHint: true` + `k8s:read` | **403** |
| NEGATIVE | Missing Bearer | **401** |
| GREEN | `list_pods` / `propose_fix` + `k8s:read` | **200** |
| GREEN | `delete_pod` + `k8s:write` | **200** |

### Create MP4 demo videos

Requires Playwright Chromium (one-time) and system `ffmpeg`:

```powershell
pip install playwright
python -m playwright install chromium
python assets/demo/cast_to_video.py --cast starling_ex_demo.cast --out assets/demo/videos/starling_ex_demo.mp4
python assets/demo/cast_to_video.py --cast mcp_security_demo.cast --out assets/demo/videos/mcp_security_demo.mp4 --title "MCP Security Policy Demo (offline)"
```

### Deploy the reference MCP server to GKE

```powershell
kubectl create namespace starling-ex-demo --dry-run=client -o yaml | kubectl apply -f -
kubectl create configmap starling-ex-code -n starling-ex-demo `
  --from-file=server.py=assets/demo/starling_ex/server.py `
  --dry-run=client -o yaml | kubectl apply -f -
kubectl apply -f assets/k8s/starling-ex-demo.yaml
kubectl rollout status deployment/starling-ex -n starling-ex-demo
kubectl port-forward -n starling-ex-demo svc/starling-ex 18080:80
python assets/demo/starling_ex/test_starling_ex.py
```

### Install Starling EX (Helm)

See [`starling-ex/README.md`](./starling-ex/README.md) for the operator chart, MCP enablement, and docs.

---

## MCP @ 2 years — highlights

Full list: [`assets/mcp-features.md`](./assets/mcp-features.md)

- Starling EX `/mcp` on Streamable HTTP with protocol `2026-07-28`
- Shadow Mode + fail-closed OPA write gate (shared contract with `warble-policy-engine`)
- Helm read tools + gated `patch_deployment_image`
- Redacted audit + OTel tracing
- Public Warble Army MCP surface: Starling, Heron Ops, ShrikeOps

---

## Contributing

See [`CONTRIBUTING.md`](./CONTRIBUTING.md). Security reports: [`SECURITY.md`](./SECURITY.md). Conduct: [`CODE_OF_CONDUCT.md`](./CODE_OF_CONDUCT.md).

Community governance and Office Hours notes also live in [`warbletech/community`](https://github.com/warbletech/community).

---

## Related

- [warbleoss.org](https://github.com/warbletech/warbleoss.org) — open-source home for the flock
- [warble-army](https://github.com/warbletech/warble-army) — Kubernetes agents + MCP umbrella
- [starling](https://github.com/warbletech/starling) — MCP server for Kubernetes ops
