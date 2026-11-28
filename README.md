# A Threat Model for MCP Servers: Tool Poisoning, Confused Deputies and OAuth 2.1

Talk materials, slide deck, live Kubernetes (`GKE`) demo, and recorded asciinema demos for **AAIF Agentic AI Day / AAIF Pune Connect**.

**Speaker:** Avinash Ravindra Patil, Founder & Principal Architect, Warble Cloud  
**Spec Baseline:** MCP Authorization & Security Considerations (revision `2026-07-28`), RFC 9728, RFC 8707

---

## Repository Contents

| Path | Purpose |
|---|---|
| `mcp-security-cfp.md` | CFP draft (30-min Technical Talk + 15-min Lightning Cut) |
| `talk-canvas.md` | Narrative arc, timing, Mermaid architecture diagrams, and 12-slide canvas |
| `presentation.md` | Marp slide deck source |
| `presentation.html` | Rendered HTML slide deck (open directly in any browser) |
| `demo/mcp_security_demo.py` | Self-contained local Python policy & OAuth 2.1 demo |
| `demo/starling_ex/server.py` | Reference HTTP/JSON-RPC MCP server (`starling-ex`) |
| `demo/starling_ex/test_starling_ex.py` | End-to-end verification script against `starling-ex` |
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
