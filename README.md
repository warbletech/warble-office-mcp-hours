# A Threat Model for MCP Servers: Tool Poisoning, Confused Deputies and OAuth 2.1

Talk materials, slide deck, live Kubernetes (`GKE`) demo, and recorded asciinema demos for **AAIF Agentic AI Day / AAIF Pune Connect**.

**Speaker:** Avinash Ravindra Patil, Founder & Principal Architect, Warble Cloud  
**Spec Baseline:** MCP Authorization & Security Considerations (revision `2026-07-28`), RFC 9728, RFC 8707

---

## Repository Contents

| Path | Purpose |
|---|---|
| `PITCH.md` | One-liner, elevator, stage open, and deck story for introducing the talk |
| `mcp-security-cfp.md` | CFP draft (30-min Technical Talk + 15-min Lightning Cut) |
| `talk-canvas.md` | Narrative arc, timing, Mermaid architecture diagrams, and 12-slide canvas |
| `presentation.md` | Marp slide deck source |
| `presentation.html` | Rendered HTML slide deck (open directly in any browser) |
| `demo/DEMO_RUNBOOK.md` | Speaker script: sample `tools/call`, PREVENTION, NEGATIVE, GREEN |
| `demo/mcp_security_demo.py` | Self-contained local Python policy & OAuth 2.1 demo |
| `demo/starling_ex/server.py` | Reference HTTP/JSON-RPC MCP server (`starling-ex`) |
| `demo/starling_ex/test_starling_ex.py` | E2E checks: sample call + NEGATIVE (403/401) + GREEN (200) |
| `demo/starling_ex_demo.cast` | Recorded asciinema v2 cast of `starling-ex` checks |
| `demo/mcp_security_demo.cast` | Recorded asciinema v2 cast of local policy demo |
| `demo/player.html` | Browser-based asciinema player for both casts |
| `k8s/starling-ex-demo.yaml` | Kubernetes Deployment + Service (`starling-ex-demo` namespace) |

---

## 1. Live GKE Environment (`warble-green-device`)

Deploy `starling-ex` to the `starling-ex-demo` namespace:

```powershell
kubectl create namespace starling-ex-demo --dry-run=client -o yaml | kubectl apply -f -
kubectl create configmap starling-ex-code -n starling-ex-demo `
  --from-file=server.py=demo/starling_ex/server.py `
  --dry-run=client -o yaml | kubectl apply -f -
kubectl apply -f k8s/starling-ex-demo.yaml
kubectl rollout status deployment/starling-ex -n starling-ex-demo
```

Port-forward and run the live verification suite:

```powershell
kubectl port-forward -n starling-ex-demo svc/starling-ex 18080:80
python demo/starling_ex/test_starling_ex.py
```

---

## 2. Play & Re-record the Demo Casts

Speaker narration and the NEGATIVE / GREEN case matrix live in [`demo/DEMO_RUNBOOK.md`](demo/DEMO_RUNBOOK.md).

### Play in Browser
Start a local static server from the repo root and open the player:

```powershell
python -m http.server 8000
# Open http://localhost:8000/demo/player.html
```

### Re-record Casts
```powershell
python demo/record_starling_ex_cast.py
python demo/record_cast.py
```

### Create MP4 demo videos
Requires Playwright Chromium (one-time) and system `ffmpeg`:

```powershell
pip install playwright
python -m playwright install chromium
python demo/cast_to_video.py --cast starling_ex_demo.cast --out demo/videos/starling_ex_demo.mp4
python demo/cast_to_video.py --cast mcp_security_demo.cast --out demo/videos/mcp_security_demo.mp4 --title "MCP Security Policy Demo (offline)"
```

Outputs:
- `demo/videos/starling_ex_demo.mp4` — primary talk demo (~18s)
- `demo/videos/mcp_security_demo.mp4` — offline backup

### Case map (what the cast shows)

| Kind | Case | Expected |
|---|---|---|
| PREVENTION | RFC 9728 PRM + audience bind + server-side scopes | Metadata + policy gates |
| NEGATIVE | Token passthrough (`aud` mismatch) | **403** |
| NEGATIVE | `delete_pod` + `readOnlyHint: true` + `k8s:read` | **403** |
| NEGATIVE | Missing Bearer | **401** |
| GREEN | `list_pods` / `propose_fix` + `k8s:read` | **200** |
| GREEN | `delete_pod` + `k8s:write` | **200** |

---

## 3. Build & Present the Slide Deck

The deck uses [Marp](https://marp.app/):

```powershell
# Render standalone HTML slides
npx --yes @marp-team/marp-cli presentation.md -o presentation.html

# Optional: export PDF (requires Chrome/Edge)
npx --yes @marp-team/marp-cli presentation.md --pdf -o presentation.pdf
```

Open `presentation.html` in a browser and press `F` for fullscreen presenter mode.
