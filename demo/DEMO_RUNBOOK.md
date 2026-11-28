# Asciinema Demo Runbook — Sample MCP Tool Call + NEGATIVE / GREEN

Use this for **AAIF / MCP Pune** slide 10. Goal: show one real `tools/call`, how prevention works, then deliberate fail (NEGATIVE) and succeed (GREEN) cases.

---

## What the audience should walk away with

| Idea | On-screen proof |
|---|---|
| Sandbox ≠ tool authorization | A bound token with only `k8s:read` cannot `delete_pod` |
| Audience binding stops passthrough | Token with `aud=https://api.github.com` → **403** |
| Hints are not enforcement | `readOnlyHint: true` on `delete_pod` → still **403** |
| Least privilege is green-path | `list_pods` / `propose_fix` with `k8s:read` → **200** |

---

## Two recording options

### A. Preferred live path (HTTP MCP server) — ~90–120s

```powershell
# Terminal 1 (or rely on record_starling_ex_cast.py which starts the server)
$env:PORT = "18080"
python demo/starling_ex/server.py

# Terminal 2 — or regenerate cast
python demo/record_starling_ex_cast.py
# writes demo/starling_ex_demo.cast
```

Play cast in browser:

```powershell
python -m http.server 8000
# open http://localhost:8000/demo/player.html
```

Create MP4 demo video from the cast:

```powershell
pip install playwright
python -m playwright install chromium
python demo/cast_to_video.py --cast starling_ex_demo.cast --out demo/videos/starling_ex_demo.mp4
```

Primary deliverable: `demo/videos/starling_ex_demo.mp4` (~18s, 1280×800, H.264).

### B. Offline backup (no server) — ~45s

```powershell
python demo/record_cast.py
# writes demo/mcp_security_demo.cast
python demo/cast_to_video.py --cast mcp_security_demo.cast --out demo/videos/mcp_security_demo.mp4 --title "MCP Security Policy Demo (offline)"
```

Use **B** if GKE / port-forward / local server fails during the talk.

---

## Sample MCP tool call (what you point at)

```json
{
  "jsonrpc": "2.0",
  "id": 1,
  "method": "tools/call",
  "params": {
    "name": "list_pods",
    "arguments": { "namespace": "default" }
  }
}
```

Authorization sits **in front of** tool execution:

1. Bearer present? else **401**
2. `aud` == this MCP resource URI? else **403** (`mcp.authz.audience`)
3. Required scope for that tool? else **403** (`mcp.authz.tool_call`)
4. Execute tool + emit redacted decision record

---

## Case matrix (say this while the cast scrolls)

### PREVENTION (controls)

| Control | Spec / pattern | Demo step |
|---|---|---|
| Publish resource metadata | RFC 9728 `/.well-known/oauth-protected-resource` | PREVENTION 1 |
| Bind tokens to this MCP URI | RFC 8707 `resource` / `aud` | Checked on every `/mcp` POST |
| Classify tools server-side | Ignore untrusted `readOnlyHint` | NEGATIVE 2 |
| Narrow scopes | `k8s:read` vs `k8s:write` | GREEN 1–3 |
| Audit without raw blast | `decision_id`, `input_hash`, `policy_path`, `bundle_revision` | Printed on every deny/allow |

### NEGATIVE (expect deny)

| # | Attack / mistake | Expected | Talk line |
|---|---|---|---|
| N1 | Forward GitHub token to MCP | **403** aud mismatch | “Passthrough breaks audience and audit.” |
| N2 | Agent sends `delete_pod` + `readOnlyHint: true` with read scope | **403** missing `k8s:write` | “Hints are advisory; policy is authoritative.” |
| N3 | No Bearer header | **401** | “When authz is on, MCP is an OAuth 2.1 resource server.” |

### GREEN (expect allow)

| # | Happy path | Expected | Talk line |
|---|---|---|---|
| G1 | `list_pods` + `k8s:read` | **200** | “Read stays available under least privilege.” |
| G2 | `propose_fix` dry-run + `k8s:read` | **200** | “Prefer propose/diff over mutate by default.” |
| G3 | `delete_pod` + `k8s:write` | **200** | “Mutate is allowed only when scope is explicit.” |

---

## 90-second speaker script (cast narration)

1. **(0–15s)** “Here is a normal MCP `tools/call`. Before the tool runs, the server checks token and policy.”
2. **(15–30s)** “Prevention first: RFC 9728 metadata publishes the exact resource URI clients must request.”
3. **(30–50s)** “Negative one: we reuse a GitHub-audience token. Spec forbids passthrough — **403**.”
4. **(50–70s)** “Negative two: poisoned or naive client sets `readOnlyHint: true` on `delete_pod`. Server ignores the hint — **403**.”
5. **(70–90s)** “Green path: same agent with `k8s:read` can `list_pods` and `propose_fix`. Mutate needs `k8s:write`. Every decision is a redacted audit record.”

---

## Live GKE (optional, same script)

```powershell
kubectl create namespace starling-ex-demo --dry-run=client -o yaml | kubectl apply -f -
kubectl create configmap starling-ex-code -n starling-ex-demo `
  --from-file=server.py=demo/starling_ex/server.py `
  --dry-run=client -o yaml | kubectl apply -f -
kubectl apply -f k8s/starling-ex-demo.yaml
kubectl rollout status deployment/starling-ex -n starling-ex-demo

kubectl port-forward -n starling-ex-demo svc/starling-ex 18080:80
python demo/starling_ex/test_starling_ex.py
```

Honesty line for Q&A: demo tokens are unsigned demo JWTs for the talk; production uses a real AS, signature verification, expiry, and PKCE S256.

---

## Rehearsal checklist

- [ ] `python demo/record_starling_ex_cast.py` exits 0 and prints SUMMARY
- [ ] `demo/player.html` plays `starling_ex_demo.cast` full screen
- [ ] You can name N1 / N2 / G1 without looking at notes
- [ ] Offline backup cast `mcp_security_demo.cast` also plays
- [ ] Slide 10 bullets match the cast section titles (PREVENTION / NEGATIVE / GREEN)
