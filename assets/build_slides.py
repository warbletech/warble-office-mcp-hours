#!/usr/bin/env python3
"""Build presentation.html from Warble Cloud ppt-template.html using a white-background light theme."""

import re
from pathlib import Path

TEMPLATE_PATH = Path(r"C:\Users\avinash\projects\warble-marketing\design-system\templates\ppt-template.html")
OUT_PATH = Path(r"C:\\Users\\avinash\\Downloads\\mcp_pune\\assets\\presentation.html")


def extract_logo_src() -> str:
    text = TEMPLATE_PATH.read_text(encoding="utf-8")
    m = re.search(r'<img src="(data:image/png;base64,[^"]+)"', text)
    if not m:
        raise RuntimeError("Could not find base64 logo in ppt-template.html")
    return m.group(1)


def main() -> None:
    logo_src = extract_logo_src()
    mark_html = f'<div class="wc-mark"><img src="{logo_src}" alt="Warble Cloud"><span>warble</span><span class="cloud">cloud</span></div>'

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@500;600;700&family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500&display=swap" rel="stylesheet">
<title>A Threat Model for MCP Servers — Warble Cloud</title>
<style>
  :root {{
    --wc-violet: #6c4eff;
    --wc-violet-light: #8a6bff;
    --wc-violet-deep: #5538d6;
    --wc-teal: #15b8a6;
    --wc-teal-text: #0a7268;
    --wc-amber: #ffb238;
    --wc-red: #dc2626;
    --wc-bg: #ffffff;
    --wc-bg-soft: #f8f8fa;
    --wc-surface: #ffffff;
    --wc-ink-900: #16161a;
    --wc-ink-600: #5c5a66;
    --wc-ink-400: #8e8b9c;
    --wc-line: rgba(22,22,26,0.09);
    --wc-line-strong: rgba(22,22,26,0.14);
    --wc-font-display: 'Space Grotesk', system-ui, sans-serif;
    --wc-font-body: 'Inter', system-ui, sans-serif;
    --wc-font-mono: 'JetBrains Mono', monospace;
    --wc-shadow-violet: 0 8px 24px -8px rgba(108,78,255,0.35);
    --wc-radius-md: 9px;
    --wc-radius-lg: 14px;
    --wc-radius-pill: 100px;
  }}
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  html {{ background: #f1f1f4; }}
  body {{
    font-family: var(--wc-font-body);
    background: #f1f1f4;
    color: var(--wc-ink-900);
    -webkit-font-smoothing: antialiased;
    padding: 36px 0 96px;
  }}
  .toolbar {{
    max-width: 1280px;
    margin: 0 auto 28px;
    padding: 0 24px;
    color: var(--wc-ink-600);
    font-family: var(--wc-font-mono);
    font-size: 12px;
    letter-spacing: 0.05em;
    text-transform: uppercase;
    display: flex;
    justify-content: space-between;
    align-items: center;
  }}
  .toolbar b {{ color: var(--wc-ink-900); }}
  .deck {{ max-width: 1280px; margin: 0 auto; display: flex; flex-direction: column; gap: 36px; padding: 0 24px; }}

  .slide {{
    position: relative;
    width: 100%;
    aspect-ratio: 16 / 9;
    background: var(--wc-surface);
    border: 1px solid var(--wc-line);
    border-radius: var(--wc-radius-lg);
    box-shadow: 0 24px 60px -28px rgba(22,22,26,0.12), 0 4px 12px -4px rgba(22,22,26,0.05);
    overflow: hidden;
    display: flex;
    flex-direction: column;
    padding: 48px 60px;
  }}
  .slide-label {{ color: var(--wc-ink-400); font-family: var(--wc-font-mono); font-size: 11px; margin-bottom: 8px; letter-spacing: 0.04em; }}

  .wc-mark {{ display: flex; align-items: center; gap: 10px; font-family: var(--wc-font-display); font-size: 15px; font-weight: 600; letter-spacing: -0.02em; color: var(--wc-ink-900); }}
  .wc-mark img {{ width: 26px; height: 26px; object-fit: contain; flex-shrink: 0; }}
  .wc-mark .cloud {{ color: var(--wc-ink-400); font-weight: 500; }}

  .glow-light {{
    position: absolute; top: 0; left: 50%; transform: translateX(-50%);
    width: 75%; height: 60%;
    background: radial-gradient(ellipse at 50% 0%, rgba(108,78,255,0.07) 0%, transparent 65%);
    pointer-events: none;
  }}

  .eyebrow {{
    display: inline-flex; align-items: center; gap: 8px;
    padding: 5px 14px 5px 11px; border-radius: var(--wc-radius-pill);
    border: 1px solid var(--wc-line-strong); color: var(--wc-ink-600);
    font-family: var(--wc-font-body); font-size: 11px; font-weight: 600; letter-spacing: 0.08em; text-transform: uppercase;
    background: var(--wc-bg-soft);
  }}
  .eyebrow .live-dot {{ width: 6px; height: 6px; border-radius: 50%; background: var(--wc-teal); box-shadow: 0 0 8px var(--wc-teal); }}

  .slide-head {{ display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 24px; position: relative; z-index: 1; }}
  .slide-kicker {{ font-family: var(--wc-font-mono); font-size: 12px; color: var(--wc-violet-deep); font-weight: 600; letter-spacing: 0.05em; text-transform: uppercase; margin-bottom: 6px; }}
  .slide-title {{ font-family: var(--wc-font-display); font-weight: 700; font-size: clamp(24px, 3vw, 34px); letter-spacing: -0.025em; color: var(--wc-ink-900); line-height: 1.15; }}
  .slide-title span {{ color: var(--wc-ink-400); }}

  /* Cover */
  .slide-cover {{ justify-content: space-between; background: #ffffff; }}
  .cover-body {{ position: relative; z-index: 1; margin: auto 0; }}
  .cover-title {{ font-family: var(--wc-font-display); font-weight: 700; font-size: clamp(32px, 4.4vw, 50px); line-height: 1.10; letter-spacing: -0.03em; max-width: 860px; color: var(--wc-ink-900); margin-top: 20px; }}
  .cover-title span {{ color: var(--wc-violet-deep); }}
  .cover-sub {{ font-size: 17px; color: var(--wc-ink-600); margin-top: 18px; max-width: 680px; line-height: 1.55; }}
  .cover-foot {{ position: relative; z-index: 1; display: flex; justify-content: space-between; align-items: flex-end; border-top: 1px solid var(--wc-line); padding-top: 18px; }}
  .cover-foot .meta {{ font-size: 13px; color: var(--wc-ink-600); }}
  .cover-foot .meta strong {{ color: var(--wc-ink-900); }}

  /* Content helpers */
  .grid-2 {{ display: grid; grid-template-columns: 1fr 1fr; gap: 24px; flex: 1; align-items: stretch; }}
  .grid-3 {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 18px; flex: 1; align-items: stretch; }}
  .card {{
    background: var(--wc-bg-soft);
    border: 1px solid var(--wc-line);
    border-radius: var(--wc-radius-md);
    padding: 24px;
    display: flex;
    flex-direction: column;
    gap: 10px;
  }}
  .card.white {{ background: #ffffff; }}
  .card-tag {{ font-family: var(--wc-font-mono); font-size: 11px; font-weight: 600; color: var(--wc-violet-deep); text-transform: uppercase; letter-spacing: 0.06em; }}
  .card-tag.teal {{ color: var(--wc-teal-text); }}
  .card-tag.red {{ color: var(--wc-red); }}
  .card h3 {{ font-family: var(--wc-font-display); font-size: 19px; font-weight: 700; color: var(--wc-ink-900); letter-spacing: -0.015em; }}
  .card p, .card li {{ font-size: 14.5px; line-height: 1.55; color: var(--wc-ink-600); }}
  .card ul {{ padding-left: 18px; display: flex; flex-direction: column; gap: 8px; }}

  .bullets {{ display: flex; flex-direction: column; gap: 14px; flex: 1; justify-content: center; }}
  .bullet-row {{
    display: flex; align-items: flex-start; gap: 16px;
    padding: 16px 20px; background: var(--wc-bg-soft);
    border: 1px solid var(--wc-line); border-radius: var(--wc-radius-md);
  }}
  .bullet-row .num {{ font-family: var(--wc-font-mono); font-size: 13px; font-weight: 600; color: var(--wc-violet-deep); padding-top: 2px; min-width: 28px; }}
  .bullet-row .txt {{ font-size: 15.5px; line-height: 1.5; color: var(--wc-ink-900); }}
  .bullet-row .txt span {{ color: var(--wc-ink-600); }}

  pre {{
    background: #f6f6f9;
    border: 1px solid var(--wc-line-strong);
    border-radius: var(--wc-radius-md);
    padding: 20px 22px;
    font-family: var(--wc-font-mono);
    font-size: 13.5px;
    line-height: 1.55;
    color: var(--wc-ink-900);
    overflow-x: auto;
  }}
  code {{ font-family: var(--wc-font-mono); font-size: 0.9em; background: rgba(108,78,255,0.08); color: var(--wc-violet-deep); padding: 2px 6px; border-radius: 4px; }}
  pre code {{ background: none; color: inherit; padding: 0; }}

  .flow-bar {{
    display: flex; align-items: center; justify-content: space-between; gap: 12px;
    background: var(--wc-bg-soft); border: 1px solid var(--wc-line); border-radius: var(--wc-radius-md);
    padding: 18px 22px; margin-bottom: 20px; font-family: var(--wc-font-mono); font-size: 13.5px;
  }}
  .flow-node {{ background: #ffffff; border: 1px solid var(--wc-line-strong); padding: 10px 14px; border-radius: 8px; font-weight: 600; color: var(--wc-ink-900); }}
  .flow-node.accent {{ border-color: var(--wc-violet); color: var(--wc-violet-deep); }}
  .flow-arrow {{ color: var(--wc-ink-400); font-weight: 700; }}

  .slide-foot {{ margin-top: auto; padding-top: 14px; display: flex; justify-content: space-between; align-items: center; border-top: 1px solid var(--wc-line); font-size: 12px; color: var(--wc-ink-400); font-family: var(--wc-font-mono); }}
  .pagenum {{ font-family: var(--wc-font-mono); font-size: 12px; color: var(--wc-ink-400); }}

  @media print {{
    html, body {{ background: #fff; padding: 0; }}
    .toolbar, .slide-label {{ display: none; }}
    .deck {{ gap: 0; padding: 0; max-width: none; }}
    .slide {{ border: none; border-radius: 0; box-shadow: none; page-break-after: always; aspect-ratio: unset; height: 100vh; width: 100vw; }}
  }}
</style>
</head>
<body>

<div class="toolbar">
  <span>Warble Cloud — <b>MCP Server Security &amp; Authorization</b> · Light Theme</span>
  <span>16:9 · Print to PDF (Ctrl+P) for clean slide export</span>
</div>

<div class="deck">

  <!-- SLIDE 01: COVER -->
  <section>
    <div class="slide-label">01 · Cover</div>
    <div class="slide slide-cover">
      <div class="glow-light"></div>
      <div style="position:relative;z-index:1;display:flex;justify-content:space-between;align-items:center;">
        {mark_html}
        <div class="eyebrow"><span class="live-dot"></span>AAIF Agentic AI Day · Pune Connect</div>
      </div>
      <div class="cover-body">
        <div class="cover-title">A Threat Model for MCP Servers: <span>Tool Poisoning, Confused Deputies &amp; OAuth 2.1</span></div>
        <div class="cover-sub">Least-privilege authorization patterns at the MCP tool boundary, grounded in MCP Authorization specification revision 2026-07-28.</div>
      </div>
      <div class="cover-foot">
        <div class="meta"><strong>Avinash Ravindra Patil</strong> · Founder &amp; Principal Architect, Warble Cloud</div>
        <div class="meta">Spec: MCP 2026-07-28 · RFC 9728 · RFC 8707 · <span class="pagenum">01 / 11</span></div>
      </div>
    </div>
  </section>

  <!-- SLIDE 02: OPENING CONTRAST -->
  <section>
    <div class="slide-label">02 · Opening Contrast</div>
    <div class="slide">
      <div class="slide-head">
        <div>
          <div class="slide-kicker">01 · Opening Contrast</div>
          <div class="slide-title">Process isolation <span>is not tool authorization.</span></div>
        </div>
        {mark_html}
      </div>
      <div class="flow-bar">
        <div class="flow-node">Sandboxed LLM Agent</div>
        <div class="flow-arrow">──(MCP Tool Call)──▶</div>
        <div class="flow-node accent">Tool Boundary (AuthZ)</div>
        <div class="flow-arrow">──▶</div>
        <div class="flow-node">GKE / API / Data</div>
      </div>
      <div class="grid-2">
        <div class="card">
          <div class="card-tag">Runtime Isolation</div>
          <h3>What a Sandbox Stops</h3>
          <ul>
            <li>Prevents container escape and host filesystem access.</li>
            <li>Constrains OS syscalls, CPU/memory, and egress.</li>
            <li>Does <strong>not</strong> stop an authorized process from calling <code>delete_pod</code>.</li>
          </ul>
        </div>
        <div class="card white">
          <div class="card-tag teal">Tool Authorization</div>
          <h3>What Matters at the MCP Boundary</h3>
          <ul>
            <li><strong>Exposure:</strong> Which tools are registered and visible.</li>
            <li><strong>Binding:</strong> How OAuth 2.1 tokens are audience-bound.</li>
            <li><strong>Trust:</strong> What the model treats as instructions in descriptions &amp; output.</li>
          </ul>
        </div>
      </div>
      <div class="slide-foot"><span>A Threat Model for MCP Servers</span><span class="pagenum">02 / 11</span></div>
    </div>
  </section>

  <!-- SLIDE 03: MCP AUTHZ SPEC BASELINE -->
  <section>
    <div class="slide-label">03 · Spec Baseline</div>
    <div class="slide">
      <div class="slide-head">
        <div>
          <div class="slide-kicker">02 · Specification Baseline (2026-07-28)</div>
          <div class="slide-title">HTTP MCP Servers as <span>OAuth 2.1 Resource Servers</span></div>
        </div>
        {mark_html}
      </div>
      <div class="bullets">
        <div class="bullet-row">
          <div class="num">01</div>
          <div class="txt"><strong>Optional in the protocol, strict when enabled:</strong> <span>When an HTTP transport enables authorization, the MCP server acts as an OAuth 2.1 Resource Server.</span></div>
        </div>
        <div class="bullet-row">
          <div class="num">02</div>
          <div class="txt"><strong>Discovery via RFC 9728:</strong> <span>Clients discover the Authorization Server through <code>/.well-known/oauth-protected-resource</code>.</span></div>
        </div>
        <div class="bullet-row">
          <div class="num">03</div>
          <div class="txt"><strong>PKCE with S256:</strong> <span>Required for public/agent clients to prevent authorization code interception.</span></div>
        </div>
        <div class="bullet-row">
          <div class="num">04</div>
          <div class="txt"><strong>Resource Indicator (RFC 8707):</strong> <span>Binds the issued access token's <code>aud</code> claim directly to the target MCP server URI.</span></div>
        </div>
      </div>
      <div class="slide-foot"><span>MCP Authorization &amp; Security Considerations (2026-07-28)</span><span class="pagenum">03 / 11</span></div>
    </div>
  </section>

  <!-- SLIDE 04: OAUTH 2.1 FLOW -->
  <section>
    <div class="slide-label">04 · OAuth 2.1 + RFC 9728 + RFC 8707 Flow</div>
    <div class="slide">
      <div class="slide-head">
        <div>
          <div class="slide-kicker">03 · Protocol Flow</div>
          <div class="slide-title">Audience-Bound <span>MCP Token Exchange</span></div>
        </div>
        {mark_html}
      </div>
      <div class="grid-2">
        <div class="card">
          <div class="card-tag">Step-by-Step</div>
          <h3>Discovery &amp; Token Binding</h3>
          <ul>
            <li><strong>1.</strong> Client: <code>GET /.well-known/oauth-protected-resource</code> on <code>starling-ex</code>.</li>
            <li><strong>2.</strong> Server returns <code>resource</code> + <code>authorization_servers</code>.</li>
            <li><strong>3.</strong> Client authenticates with AS using <strong>PKCE S256</strong> + <code>resource=https://starling-ex.warble.internal/mcp</code>.</li>
            <li><strong>4.</strong> MCP Server verifies signature, expiry, <code>aud == self</code>, and narrow <code>scope</code>.</li>
          </ul>
        </div>
        <div class="card white">
          <div class="card-tag teal">RFC 9728 Metadata Payload</div>
          <pre><code>{{
  "resource": "https://starling-ex.warble.internal/mcp",
  "authorization_servers": [
    "https://auth.warble.internal"
  ],
  "scopes_supported": [
    "k8s:read",
    "k8s:write"
  ]
}}</code></pre>
        </div>
      </div>
      <div class="slide-foot"><span>RFC 9728 + RFC 8707</span><span class="pagenum">04 / 11</span></div>
    </div>
  </section>

  <!-- SLIDE 05: TOKEN PASSTHROUGH -->
  <section>
    <div class="slide-label">05 · Failure Mode 1 — Token Passthrough</div>
    <div class="slide">
      <div class="slide-head">
        <div>
          <div class="slide-kicker">04 · Failure Mode 1</div>
          <div class="slide-title">Token Passthrough <span>is Explicitly Forbidden</span></div>
        </div>
        {mark_html}
      </div>
      <div class="grid-2">
        <div class="card">
          <div class="card-tag red">Anti-Pattern</div>
          <h3>Forwarding Upstream Tokens</h3>
          <ul>
            <li>Client holds a token for another API (e.g. <code>aud: https://api.github.com</code>) and forwards it to the MCP server.</li>
            <li>Breaks audience binding (RFC 8707) and audit attribution.</li>
            <li>Widens blast radius if the MCP server is compromised.</li>
          </ul>
        </div>
        <div class="card white">
          <div class="card-tag teal">Enforcement in starling-ex</div>
          <h3>403 Invalid Audience</h3>
          <pre><code>if token["aud"] != RESOURCE_URI:
    return 403, emit_decision(
        allow=False,
        policy_path="mcp.authz.audience",
        reason="token passthrough rejected"
    )</code></pre>
        </div>
      </div>
      <div class="slide-foot"><span>Spec Rule: Token passthrough is forbidden</span><span class="pagenum">05 / 11</span></div>
    </div>
  </section>

  <!-- SLIDE 06: CONFUSED DEPUTY & OMNIBUS SCOPES -->
  <section>
    <div class="slide-label">06 · Confused Deputy &amp; Omnibus Scopes</div>
    <div class="slide">
      <div class="slide-head">
        <div>
          <div class="slide-kicker">05 · Failure Modes 2 &amp; 3</div>
          <div class="slide-title">Confused Deputies <span>&amp; Omnibus Scopes</span></div>
        </div>
        {mark_html}
      </div>
      <div class="grid-2">
        <div class="card">
          <div class="card-tag red">Confused Deputy Proxies</div>
          <h3>Static Client ID Without Consent</h3>
          <ul>
            <li>An MCP proxy reuses a static <code>client_id</code> toward a 3rd-party Authorization Server without per-client consent.</li>
            <li><strong>2026-07-28 update:</strong> Dynamic Client Registration (DCR) is deprecated in favor of Client ID Metadata Documents — confused-deputy risk still applies to proxies.</li>
          </ul>
        </div>
        <div class="card white">
          <div class="card-tag">Scope Minimization</div>
          <h3>Omnibus Scopes Enlarge Leaks</h3>
          <ul>
            <li>Broad scopes (<code>admin</code>, <code>*</code>) turn any token leak into full-cluster compromise.</li>
            <li>A scope claim alone does <strong>not</strong> authorize a specific tool call.</li>
            <li><strong>Pattern:</strong> Narrow scopes (<code>k8s:read</code> vs <code>k8s:write</code>) + per-tool server-side authorization.</li>
          </ul>
        </div>
      </div>
      <div class="slide-foot"><span>Per-client consent + narrow scopes</span><span class="pagenum">06 / 11</span></div>
    </div>
  </section>

  <!-- SLIDE 07: TOOL POISONING & READONLYHINT -->
  <section>
    <div class="slide-label">07 · Tool Poisoning &amp; readOnlyHint</div>
    <div class="slide">
      <div class="slide-head">
        <div>
          <div class="slide-kicker">06 · Failure Mode 4</div>
          <div class="slide-title">Tool Poisoning <span>&amp; The readOnlyHint Trap</span></div>
        </div>
        {mark_html}
      </div>
      <div class="grid-2">
        <div class="card">
          <div class="card-tag red">Untrusted Metadata</div>
          <h3>Descriptions Are Model Instructions</h3>
          <ul>
            <li>Tool names, descriptions, schemas, and annotations are <strong>model-readable text</strong>.</li>
            <li>A poisoned description can steer the agent toward <em>another</em> server's tools without ever executing.</li>
            <li><code>readOnlyHint</code> is a <strong>hint, not enforcement</strong>, unless it comes from a server you already trust.</li>
          </ul>
        </div>
        <div class="card white">
          <div class="card-tag teal">Authoritative Server Policy</div>
          <h3>Ignore Untrusted Hints</h3>
          <pre><code>// Request claims readOnlyHint: true
{{"name": "delete_pod", "readOnlyHint": true}}

// Server policy overrides hint:
"Denied 'delete_pod': missing 'k8s:write'
 scope (readOnlyHint=True ignored)"</code></pre>
        </div>
      </div>
      <div class="slide-foot"><span>Treat tool definitions as untrusted input</span><span class="pagenum">07 / 11</span></div>
    </div>
  </section>

  <!-- SLIDE 08: PROMPT INJECTION VIA TOOL OUTPUT -->
  <section>
    <div class="slide-label">08 · Prompt Injection via Tool Output</div>
    <div class="slide">
      <div class="slide-head">
        <div>
          <div class="slide-kicker">07 · Untrusted Tool Results</div>
          <div class="slide-title">Prompt Injection <span>Through Tool Output</span></div>
        </div>
        {mark_html}
      </div>
      <div class="grid-3">
        <div class="card">
          <div class="card-tag">Pattern 1</div>
          <h3>Expose Fewer Tools</h3>
          <p>Minimize the tool surface area per agent role. Never expose destructive tools when read-only diagnostics suffice.</p>
        </div>
        <div class="card white">
          <div class="card-tag teal">Pattern 2</div>
          <h3>Read-Only + Propose Fixes</h3>
          <p>Default tools to read-only and emit dry-run diffs (<code>propose_fix</code>), as <code>warble-flock</code> Kubernetes tools already do.</p>
        </div>
        <div class="card">
          <div class="card-tag">Pattern 3</div>
          <h3>Human-in-the-Loop</h3>
          <p>Untrusted tool output re-enters the model context. Require explicit human approval for sensitive or mutating calls.</p>
        </div>
      </div>
      <div class="slide-foot"><span>Reduce what a confused agent can do</span><span class="pagenum">08 / 11</span></div>
    </div>
  </section>

  <!-- SLIDE 09: REDACTED DECISION RECORDS -->
  <section>
    <div class="slide-label">09 · Redacted Decision Records</div>
    <div class="slide">
      <div class="slide-head">
        <div>
          <div class="slide-kicker">08 · Audit Evidence</div>
          <div class="slide-title">Redacted Decision Records <span>for Every Tool Call</span></div>
        </div>
        {mark_html}
      </div>
      <div class="grid-2">
        <div class="card">
          <div class="card-tag teal">What We Record</div>
          <h3>Verifiable Without Leaking Secrets</h3>
          <ul>
            <li><code>decision_id</code> — unique correlation ID per evaluation</li>
            <li><code>input_hash</code> — SHA-256 of canonicalized request</li>
            <li><code>policy_path</code> — exact policy rule evaluated</li>
            <li><code>bundle_revision</code> — signed/versioned policy bundle</li>
          </ul>
        </div>
        <div class="card white">
          <div class="card-tag">Sample Output</div>
          <pre><code>{{
  "decision_id": "daaa8213",
  "allow": false,
  "input_hash": "sha256:d45f8208103692bf",
  "policy_path": "mcp.authz.tool_call",
  "bundle_revision": "2026-11-27.1",
  "reason": "Denied 'delete_pod': missing 'k8s:write'"
}}</code></pre>
        </div>
      </div>
      <div class="slide-foot"><span>Audit evidence without raw payload exposure</span><span class="pagenum">09 / 11</span></div>
    </div>
  </section>

  <!-- SLIDE 10: DEMO -->
  <section>
    <div class="slide-label">10 · Demo</div>
    <div class="slide">
      <div class="slide-head">
        <div>
          <div class="slide-kicker">09 · Live GKE &amp; Recorded Casts</div>
          <div class="slide-title"><code>starling-ex</code> Demo <span>on GKE (warble-green-device)</span></div>
        </div>
        {mark_html}
      </div>
      <div class="bullets">
        <div class="bullet-row">
          <div class="num">01</div>
          <div class="txt"><strong>PREVENTION:</strong> <span>RFC 9728 discovery + RFC 8707 <code>aud</code> bind + server-side scopes (hints ignored).</span></div>
        </div>
        <div class="bullet-row">
          <div class="num">02</div>
          <div class="txt"><strong>NEGATIVE (403/401):</strong> <span>Token passthrough, <code>readOnlyHint</code> trap on <code>delete_pod</code>, missing Bearer.</span></div>
        </div>
        <div class="bullet-row">
          <div class="num">03</div>
          <div class="txt"><strong>GREEN (200):</strong> <code>list_pods</code> / <code>propose_fix</code> <span>with <code>k8s:read</code>; <code>delete_pod</code> only with <code>k8s:write</code>.</span></div>
        </div>
        <div class="bullet-row">
          <div class="num">04</div>
          <div class="txt"><strong>Evidence:</strong> <span>Every allow/deny emits a redacted decision record (<code>decision_id</code>, <code>input_hash</code>, <code>policy_path</code>).</span></div>
        </div>
      </div>
      <div class="slide-foot"><span>demo/DEMO_RUNBOOK.md · demo/starling_ex_demo.cast · demo/player.html</span><span class="pagenum">10 / 11</span></div>
    </div>
  </section>

  <!-- SLIDE 11: KEY TAKEAWAYS & HONESTY LINE -->
  <section>
    <div class="slide-label">11 · Takeaways</div>
    <div class="slide">
      <div class="slide-head">
        <div>
          <div class="slide-kicker">10 · Summary</div>
          <div class="slide-title">Three Takeaways <span>for MCP Practitioners</span></div>
        </div>
        {mark_html}
      </div>
      <div class="grid-3">
        <div class="card">
          <div class="card-tag">1 · Untrusted I/O</div>
          <h3>Never Trust Tool Hints</h3>
          <p>Treat tool definitions and results as untrusted. <code>readOnlyHint</code> is a hint, not a security control.</p>
        </div>
        <div class="card white">
          <div class="card-tag teal">2 · OAuth 2.1 (2026-07-28)</div>
          <h3>Bind &amp; Minimize</h3>
          <p>Use RFC 9728 + PKCE S256 + RFC 8707 audience binding. Forbid passthrough and prevent confused deputies.</p>
        </div>
        <div class="card">
          <div class="card-tag">3 · Least Privilege</div>
          <h3>Propose &amp; Audit</h3>
          <p>Expose fewer tools, default to read-only (<code>propose_fix</code>), and emit redacted decision records.</p>
        </div>
      </div>
      <div class="slide-foot">
        <span>Honesty note: Starling credit metering runs on GKE today; related Apache-2.0 OPA MCP gateway is proven in CI and locally.</span>
        <span class="pagenum">11 / 11</span>
      </div>
    </div>
  </section>

</div>

</body>
</html>
"""
    OUT_PATH.write_text(html, encoding="utf-8")
    print(f"Wrote {OUT_PATH} ({len(html)} bytes)")


if __name__ == "__main__":
    main()
