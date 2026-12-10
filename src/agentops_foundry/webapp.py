"""State-of-the-art Enterprise Command Center Web UI served by FastAPI at GET /."""

from __future__ import annotations


def get_saas_dashboard_html() -> str:
    """Return the interactive AgentOps Sovereign OS / AgentOps Cloud enterprise web application HTML."""
    return r"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>AgentOps Sovereign OS — AgentOps Cloud Autonomous Enterprise Workstation</title>
  <meta name="description" content="8-Agent Autonomous Enterprise AI Operating System & Commercial SaaS Platform: Swarm Autopilot, OWASP SecOps Sentinel, Code Doctor, Contract Redliner, SRE Commander, FinOps Arbitrage, CSV-to-BI, and FastMCP 10-Tool Hub." />
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500;600&display=swap" rel="stylesheet" />
  <style>
    :root {
      --bg-canvas: #080c14;
      --bg-rail: #0d131f;
      --bg-surface: #111827;
      --bg-elevated: #161f30;
      --border: #1e293b;
      --border-strong: #334155;
      --fg-primary: #f1f5f9;
      --fg-secondary: #cbd5e1;
      --fg-muted: #94a3b8;
      --cyan: #06b6d4;
      --cyan-dim: rgba(6, 182, 212, 0.14);
      --emerald: #10b981;
      --emerald-dim: rgba(16, 185, 129, 0.14);
      --amber: #f59e0b;
      --amber-dim: rgba(245, 158, 11, 0.14);
      --rose: #f43f5e;
      --rose-dim: rgba(244, 63, 94, 0.14);
      --font-sans: "Inter", system-ui, -apple-system, sans-serif;
      --font-mono: "JetBrains Mono", ui-monospace, SFMono-Regular, monospace;
      --shadow-card: 0 1px 2px rgba(0, 0, 0, 0.45), inset 0 1px 0 rgba(255, 255, 255, 0.03);
    }

    * { box-sizing: border-box; }

    html, body {
      margin: 0;
      padding: 0;
      min-height: 100vh;
      background: var(--bg-canvas);
      color: var(--fg-primary);
      font-family: var(--font-sans);
      font-size: 13.5px;
      line-height: 1.5;
      -webkit-font-smoothing: antialiased;
    }

    .app-shell {
      display: grid;
      grid-template-rows: auto auto 1fr;
      min-height: 100vh;
    }

    /* TOP COMMAND BAR */
    .command-bar {
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 16px;
      flex-wrap: wrap;
      padding: 12px 20px;
      background: var(--bg-rail);
      border-bottom: 1px solid var(--border);
    }
    .brand-block {
      display: flex;
      align-items: center;
      gap: 12px;
    }
    .brand-mark {
      width: 34px;
      height: 34px;
      border-radius: 8px;
      background: var(--bg-elevated);
      border: 1px solid var(--border-strong);
      display: grid;
      place-items: center;
      color: var(--cyan);
      font-family: var(--font-mono);
      font-weight: 700;
      font-size: 14px;
      flex-shrink: 0;
    }
    .brand-title {
      margin: 0;
      font-size: 16px;
      font-weight: 700;
      letter-spacing: -0.02em;
      color: var(--fg-primary);
    }
    .brand-sub {
      font-size: 12px;
      color: var(--fg-muted);
    }

    .kpi-strip {
      display: flex;
      align-items: center;
      gap: 10px;
      flex-wrap: wrap;
    }
    .kpi-chip {
      background: var(--bg-surface);
      border: 1px solid var(--border);
      border-radius: 8px;
      padding: 6px 12px;
      box-shadow: var(--shadow-card);
      min-width: 112px;
    }
    .kpi-label {
      font-size: 10.5px;
      text-transform: uppercase;
      letter-spacing: 0.05em;
      color: var(--fg-muted);
    }
    .kpi-val {
      font-family: var(--font-mono);
      font-variant-numeric: tabular-nums;
      font-size: 14px;
      font-weight: 600;
      color: var(--fg-primary);
      margin-top: 1px;
    }
    .kpi-val.cyan { color: var(--cyan); }
    .kpi-val.emerald { color: var(--emerald); }

    /* TENANT & BYOK STRIP */
    .control-strip {
      display: flex;
      align-items: center;
      justify-content: space-between;
      flex-wrap: wrap;
      gap: 10px;
      padding: 9px 20px;
      background: #0a0f1a;
      border-bottom: 1px solid var(--border);
      font-size: 12.5px;
    }
    .control-group {
      display: flex;
      align-items: center;
      gap: 10px;
      flex-wrap: wrap;
    }
    label.inline-lbl {
      display: inline-flex;
      align-items: center;
      gap: 6px;
      color: var(--fg-muted);
      font-size: 12px;
      font-weight: 500;
    }

    input, select, textarea {
      background: var(--bg-canvas);
      color: var(--fg-primary);
      border: 1px solid var(--border);
      border-radius: 7px;
      padding: 7px 10px;
      font-size: 12.5px;
      font-family: var(--font-sans);
      transition: border-color 0.15s ease;
    }
    input:focus, select:focus, textarea:focus {
      outline: none;
      border-color: var(--cyan);
    }
    textarea {
      width: 100%;
      font-family: var(--font-mono);
      font-size: 12px;
      line-height: 1.5;
      resize: vertical;
    }

    button {
      background: var(--cyan);
      color: #06222c;
      border: 1px solid transparent;
      border-radius: 7px;
      padding: 8px 14px;
      font-size: 12.5px;
      font-weight: 600;
      font-family: var(--font-sans);
      cursor: pointer;
      transition: transform 0.12s ease, opacity 0.12s ease, background-color 0.15s ease;
      display: inline-flex;
      align-items: center;
      gap: 6px;
    }
    button:hover { opacity: 0.92; }
    button:active { transform: translateY(1px); }
    button:disabled { opacity: 0.55; cursor: wait; }
    button.btn-secondary {
      background: var(--bg-elevated);
      color: var(--fg-secondary);
      border-color: var(--border-strong);
    }
    button.btn-emerald {
      background: var(--emerald);
      color: #04251a;
    }
    button.btn-amber {
      background: var(--amber);
      color: #2c1803;
    }

    /* WORKSTATION 3-COLUMN LAYOUT */
    .workstation {
      display: grid;
      grid-template-columns: 256px minmax(0, 1fr) 310px;
      min-height: 0;
    }
    @media (max-width: 1240px) {
      .workstation {
        grid-template-columns: 230px minmax(0, 1fr);
      }
      .inspector-pane {
        grid-column: 1 / -1;
        border-left: none !important;
        border-top: 1px solid var(--border);
      }
    }
    @media (max-width: 820px) {
      .workstation {
        grid-template-columns: 1fr;
      }
      .nav-rail {
        border-right: none !important;
        border-bottom: 1px solid var(--border);
      }
    }

    /* LEFT NAV RAIL */
    .nav-rail {
      background: var(--bg-rail);
      border-right: 1px solid var(--border);
      padding: 14px 10px;
      display: flex;
      flex-direction: column;
      gap: 14px;
    }
    .nav-section-title {
      padding: 0 10px;
      font-size: 10.5px;
      font-weight: 600;
      text-transform: uppercase;
      letter-spacing: 0.08em;
      color: var(--fg-muted);
      margin-bottom: 4px;
    }
    .nav-btn {
      width: 100%;
      justify-content: space-between;
      background: transparent;
      color: var(--fg-secondary);
      border: 1px solid transparent;
      padding: 8px 10px;
      border-radius: 8px;
      text-align: left;
      font-size: 12.5px;
      font-weight: 500;
      margin-bottom: 2px;
    }
    .nav-btn:hover {
      background: var(--bg-surface);
      color: var(--fg-primary);
      opacity: 1;
    }
    .nav-btn.active {
      background: var(--bg-elevated);
      color: var(--cyan);
      border-color: var(--border-strong);
      font-weight: 600;
    }
    .nav-kbd {
      font-family: var(--font-mono);
      font-size: 10.5px;
      color: var(--fg-muted);
      background: var(--bg-canvas);
      border: 1px solid var(--border);
      padding: 1px 6px;
      border-radius: 4px;
    }

    /* CENTER CANVAS */
    .main-canvas {
      padding: 18px 20px;
      overflow-y: auto;
    }
    .view-header {
      display: flex;
      justify-content: space-between;
      align-items: flex-start;
      flex-wrap: wrap;
      gap: 12px;
      margin-bottom: 14px;
      padding-bottom: 12px;
      border-bottom: 1px solid var(--border);
    }
    .view-header h2 {
      margin: 0;
      font-size: 18px;
      font-weight: 600;
      letter-spacing: -0.01em;
    }
    .view-header p {
      margin: 4px 0 0;
      color: var(--fg-muted);
      font-size: 12.5px;
    }

    .split-grid {
      display: grid;
      grid-template-columns: minmax(0, 1fr) minmax(0, 1fr);
      gap: 16px;
      align-items: start;
    }
    @media (max-width: 980px) {
      .split-grid { grid-template-columns: 1fr; }
    }

    .surface-card {
      background: var(--bg-surface);
      border: 1px solid var(--border);
      border-radius: 10px;
      padding: 16px;
      box-shadow: var(--shadow-card);
    }
    .surface-title {
      font-size: 13.5px;
      font-weight: 600;
      margin: 0 0 10px;
      color: var(--fg-primary);
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 8px;
    }

    .toolbar-row {
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 8px;
      flex-wrap: wrap;
      margin-bottom: 10px;
    }
    .file-drop-label {
      display: inline-flex;
      align-items: center;
      gap: 6px;
      padding: 5px 10px;
      border-radius: 6px;
      border: 1px dashed var(--border-strong);
      background: var(--bg-canvas);
      color: var(--fg-secondary);
      font-size: 11.5px;
      cursor: pointer;
    }
    .file-drop-label:hover {
      border-color: var(--cyan);
      color: var(--cyan);
    }

    .badge {
      display: inline-flex;
      align-items: center;
      padding: 2px 8px;
      border-radius: 5px;
      font-family: var(--font-mono);
      font-size: 11px;
      font-weight: 600;
    }
    .badge-cyan { background: var(--cyan-dim); color: var(--cyan); }
    .badge-emerald { background: var(--emerald-dim); color: var(--emerald); }
    .badge-amber { background: var(--amber-dim); color: var(--amber); }
    .badge-rose { background: var(--rose-dim); color: var(--rose); }

    .metrics-row {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(130px, 1fr));
      gap: 10px;
      margin-bottom: 12px;
    }
    .stat-box {
      background: var(--bg-canvas);
      border: 1px solid var(--border);
      border-radius: 8px;
      padding: 10px 12px;
    }
    .stat-box .lbl { font-size: 11px; color: var(--fg-muted); }
    .stat-box .val {
      font-family: var(--font-mono);
      font-variant-numeric: tabular-nums;
      font-size: 17px;
      font-weight: 700;
      margin-top: 2px;
    }

    /* DIFF & STRUCTURED CODE */
    .diff-box {
      background: var(--bg-canvas);
      border: 1px solid var(--border);
      border-radius: 8px;
      padding: 10px 12px;
      font-family: var(--font-mono);
      font-size: 11.5px;
      overflow-x: auto;
      line-height: 1.55;
      max-height: 380px;
      overflow-y: auto;
    }
    .diff-add { display: block; background: rgba(16, 185, 129, 0.13); color: #6ee7b7; padding: 0 4px; }
    .diff-del { display: block; background: rgba(244, 63, 94, 0.14); color: #fda4af; padding: 0 4px; }
    .diff-hdr { display: block; color: var(--cyan); font-weight: 600; }
    .diff-ctx { display: block; color: var(--fg-muted); padding: 0 4px; }

    /* LEGAL CLAUSE & FINDING LISTS */
    .finding-item {
      background: var(--bg-canvas);
      border: 1px solid var(--border);
      border-radius: 8px;
      padding: 10px 12px;
      margin-bottom: 8px;
    }
    .finding-head {
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 8px;
      margin-bottom: 5px;
      font-weight: 600;
      font-size: 12.5px;
    }

    table {
      width: 100%;
      border-collapse: collapse;
      font-size: 12px;
      margin-top: 8px;
    }
    th, td {
      padding: 8px 10px;
      border-bottom: 1px solid var(--border);
      text-align: left;
    }
    th {
      color: var(--fg-muted);
      font-weight: 600;
      font-size: 11px;
      text-transform: uppercase;
      letter-spacing: 0.04em;
    }

    pre.term {
      background: var(--bg-canvas);
      border: 1px solid var(--border);
      border-radius: 8px;
      padding: 12px;
      font-family: var(--font-mono);
      font-size: 11.5px;
      overflow-x: auto;
      white-space: pre-wrap;
      max-height: 360px;
      overflow-y: auto;
      margin: 0;
    }

    img.chart-frame {
      width: 100%;
      border-radius: 8px;
      border: 1px solid var(--border);
      margin-top: 10px;
      display: block;
    }

    /* SWARM DAG SVG */
    .dag-card {
      background: var(--bg-surface);
      border: 1px solid var(--border);
      border-radius: 10px;
      padding: 14px 16px;
      margin-bottom: 16px;
    }
    .dag-svg {
      width: 100%;
      height: auto;
      display: block;
    }

    /* RIGHT INSPECTOR PANE */
    .inspector-pane {
      background: var(--bg-rail);
      border-left: 1px solid var(--border);
      padding: 16px 14px;
      display: flex;
      flex-direction: column;
      gap: 14px;
    }
    .span-row {
      margin-bottom: 9px;
    }
    .span-meta {
      display: flex;
      justify-content: space-between;
      font-size: 11.5px;
      font-family: var(--font-mono);
      margin-bottom: 3px;
    }
    .span-track {
      height: 7px;
      background: var(--bg-canvas);
      border-radius: 999px;
      overflow: hidden;
      border: 1px solid var(--border);
    }
    .span-fill {
      height: 100%;
      background: var(--cyan);
      border-radius: 999px;
      transition: width 0.3s ease;
    }

    .paywall-banner {
      background: var(--rose-dim);
      border: 1px solid var(--rose);
      color: #fecdd3;
      padding: 10px 14px;
      border-radius: 8px;
      margin-bottom: 14px;
      font-size: 12.5px;
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 10px;
    }

    .tier-grid {
      display: grid;
      grid-template-columns: repeat(3, minmax(0, 1fr));
      gap: 14px;
      margin-bottom: 16px;
    }
    @media (max-width: 960px) { .tier-grid { grid-template-columns: 1fr; } }

    /* MODAL PREVIEW */
    .modal-backdrop {
      position: fixed;
      inset: 0;
      background: rgba(2, 6, 12, 0.84);
      display: grid;
      place-items: center;
      z-index: 999;
      padding: 20px;
    }
    .modal-sheet {
      width: min(1040px, 96vw);
      height: 88vh;
      background: var(--bg-surface);
      border: 1px solid var(--border-strong);
      border-radius: 12px;
      display: grid;
      grid-template-rows: auto 1fr;
      overflow: hidden;
    }
    .modal-bar {
      display: flex;
      justify-content: space-between;
      align-items: center;
      padding: 10px 16px;
      background: var(--bg-rail);
      border-bottom: 1px solid var(--border);
    }
    iframe#preview-frame {
      width: 100%;
      height: 100%;
      border: none;
      background: #080c14;
    }

    .hidden { display: none !important; }
    .muted { color: var(--fg-muted); font-size: 12px; }
  </style>
</head>
<body>
  <div class="app-shell">
    <!-- TOP BAR -->
    <header class="command-bar">
      <div class="brand-block">
        <div class="brand-mark">AΩ</div>
        <div>
          <h1 class="brand-title">AgentOps Sovereign OS <span class="badge badge-cyan" style="margin-left:6px;">v0.3 Enterprise · AgentOps Cloud</span></h1>
          <div class="brand-sub">8 Autonomous Enterprise Agents · 5-Agent Swarm Autopilot · 10-Tool FastMCP Hub · $0.00 Owner COGS</div>
        </div>
      </div>
      <div class="kpi-strip">
        <div class="kpi-chip"><div class="kpi-label">Active MRR</div><div class="kpi-val cyan" id="kpi-mrr">$198/mo</div></div>
        <div class="kpi-chip"><div class="kpi-label">Credits Left</div><div class="kpi-val" id="kpi-credits">2000</div></div>
        <div class="kpi-chip"><div class="kpi-label">White-Label</div><div class="kpi-val emerald" id="kpi-wl">Unlocked</div></div>
        <div class="kpi-chip"><div class="kpi-label">API Savings</div><div class="kpi-val emerald" id="kpi-saved">$0.00</div></div>
        <div class="kpi-chip"><div class="kpi-label">Owner COGS</div><div class="kpi-val emerald">$0.00</div></div>
      </div>
    </header>

    <!-- TENANT & BYOK STRIP -->
    <section class="control-strip" aria-label="Tenant and BYOK Execution Controls">
      <div class="control-group">
        <label class="inline-lbl">Tenant Workspace:
          <select id="tenant-select" onchange="refreshStatus()">
            <option value="sk_agency_demo_03">Apex AI Agency ($149/mo · White-Label)</option>
            <option value="sk_pro_demo_02">Growth Builder Pro ($49/mo · BYOK)</option>
            <option value="sk_free_demo_01">Starter Trial Free ($0/mo · 5 Credits)</option>
          </select>
        </label>
        <label class="inline-lbl">LLM Engine / BYOK:
          <select id="byok-provider">
            <option value="">Built-In Zero-Cost Engine ($0.00)</option>
            <option value="gemini">Customer Gemini Key (BYOK)</option>
            <option value="openai">Customer OpenAI Key (BYOK)</option>
            <option value="anthropic">Customer Anthropic Key (BYOK)</option>
            <option value="ollama">Local Ollama Endpoint ($0.00)</option>
          </select>
        </label>
        <input id="byok-key" type="password" placeholder="Optional customer BYOK key" style="width:190px;" />
      </div>
      <div class="control-group">
        <span class="muted">Shortcuts: press <span class="nav-kbd">1</span>–<span class="nav-kbd">9</span> to switch studios</span>
        <button class="btn-secondary" onclick="switchView('hub')">Pricing &amp; 10-Tool MCP Hub</button>
      </div>
    </section>

    <!-- 3-COLUMN WORKSTATION -->
    <div class="workstation">
      <!-- LEFT RAIL -->
      <aside class="nav-rail" aria-label="Enterprise Agent Navigation">
        <div>
          <div class="nav-section-title">Autopilot Command</div>
          <button class="nav-btn active" id="nav-swarm" onclick="switchView('swarm')"><span>Nexus 5-Agent Swarm</span><span class="nav-kbd">1</span></button>
        </div>
        <div>
          <div class="nav-section-title">Engineering &amp; SecOps</div>
          <button class="nav-btn" id="nav-secops" onclick="switchView('secops')"><span>OWASP SecOps Sentinel</span><span class="nav-kbd">2</span></button>
          <button class="nav-btn" id="nav-code" onclick="switchView('code')"><span>Python Code Doctor</span><span class="nav-kbd">3</span></button>
          <button class="nav-btn" id="nav-sre" onclick="switchView('sre')"><span>SRE Incident Commander</span><span class="nav-kbd">4</span></button>
        </div>
        <div>
          <div class="nav-section-title">Revenue, Data &amp; Legal</div>
          <button class="nav-btn" id="nav-bi" onclick="switchView('bi')"><span>White-Label CSV → BI</span><span class="nav-kbd">5</span></button>
          <button class="nav-btn" id="nav-legal" onclick="switchView('legal')"><span>Contract Redline AI</span><span class="nav-kbd">6</span></button>
          <button class="nav-btn" id="nav-finops" onclick="switchView('finops')"><span>FinOps LLM Arbitrage</span><span class="nav-kbd">7</span></button>
        </div>
        <div>
          <div class="nav-section-title">Governance &amp; Platform</div>
          <button class="nav-btn" id="nav-audit" onclick="switchView('audit')"><span>Citation &amp; Hallucination Guard</span><span class="nav-kbd">8</span></button>
          <button class="nav-btn" id="nav-hub" onclick="switchView('hub')"><span>FastMCP 10-Tool Hub &amp; Billing</span><span class="nav-kbd">9</span></button>
        </div>
      </aside>

      <!-- CENTER CANVAS -->
      <main class="main-canvas">
        <div id="paywall-box" class="paywall-banner hidden">
          <span id="paywall-msg"></span>
          <button class="btn-emerald" onclick="switchView('hub')">Upgrade Tier</button>
        </div>

        <!-- VIEW 1: NEXUS 5-AGENT SWARM AUTOPILOT -->
        <section id="view-swarm">
          <div class="view-header">
            <div>
              <h2>Nexus 5-Agent Swarm Autopilot</h2>
              <p>Dispatches 5 specialized agents sequentially across security hardening, AST verification, FinOps ROI arbitrage, and citation grounding.</p>
            </div>
            <div style="display:flex;gap:8px;flex-wrap:wrap;">
              <select id="swarm-preset" onchange="applySwarmPreset()">
                <option value="fintech">Preset: Fintech Auth &amp; SQL Hotfix</option>
                <option value="devops">Preset: CI Deployment Runner Hardening</option>
              </select>
              <button id="btn-run-swarm" onclick="runSwarmAutopilot()">Launch 5-Agent Swarm Mission</button>
            </div>
          </div>

          <div class="dag-card">
            <div class="surface-title"><span>Live Multi-Agent Orchestration DAG</span><span class="badge badge-cyan" id="dag-status-badge">READY · 5 NODES</span></div>
            <svg class="dag-svg" viewBox="0 0 920 110" role="img" aria-label="5-Stage Multi-Agent Execution Graph">
              <defs>
                <marker id="arrow-cyan" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
                  <path d="M 0 1 L 10 5 L 0 9 z" fill="#334155"></path>
                </marker>
              </defs>
              <line x1="158" y1="55" x2="196" y2="55" stroke="#334155" stroke-width="2" marker-end="url(#arrow-cyan)" />
              <line x1="346" y1="55" x2="384" y2="55" stroke="#334155" stroke-width="2" marker-end="url(#arrow-cyan)" />
              <line x1="534" y1="55" x2="572" y2="55" stroke="#334155" stroke-width="2" marker-end="url(#arrow-cyan)" />
              <line x1="722" y1="55" x2="760" y2="55" stroke="#334155" stroke-width="2" marker-end="url(#arrow-cyan)" />

              <g id="node-router">
                <rect x="8" y="20" width="150" height="70" rx="9" fill="#0d131f" stroke="#334155" stroke-width="1.5" />
                <text x="83" y="47" text-anchor="middle" fill="#f1f5f9" font-size="12" font-weight="600">1. Cost Router</text>
                <text x="83" y="68" text-anchor="middle" fill="#94a3b8" font-size="10.5" id="dag-lbl-1">Zero-Key Gate</text>
              </g>
              <g id="node-secops">
                <rect x="196" y="20" width="150" height="70" rx="9" fill="#0d131f" stroke="#334155" stroke-width="1.5" />
                <text x="271" y="47" text-anchor="middle" fill="#f1f5f9" font-size="12" font-weight="600">2. SecOps Sentinel</text>
                <text x="271" y="68" text-anchor="middle" fill="#94a3b8" font-size="10.5" id="dag-lbl-2">OWASP + Patch</text>
              </g>
              <g id="node-code">
                <rect x="384" y="20" width="150" height="70" rx="9" fill="#0d131f" stroke="#334155" stroke-width="1.5" />
                <text x="459" y="47" text-anchor="middle" fill="#f1f5f9" font-size="12" font-weight="600">3. Code Doctor</text>
                <text x="459" y="68" text-anchor="middle" fill="#94a3b8" font-size="10.5" id="dag-lbl-3">AST Invariant</text>
              </g>
              <g id="node-finops">
                <rect x="572" y="20" width="150" height="70" rx="9" fill="#0d131f" stroke="#334155" stroke-width="1.5" />
                <text x="647" y="47" text-anchor="middle" fill="#f1f5f9" font-size="12" font-weight="600">4. FinOps Architect</text>
                <text x="647" y="68" text-anchor="middle" fill="#94a3b8" font-size="10.5" id="dag-lbl-4">3-Tier Arbitrage</text>
              </g>
              <g id="node-critic">
                <rect x="760" y="20" width="152" height="70" rx="9" fill="#0d131f" stroke="#334155" stroke-width="1.5" />
                <text x="836" y="47" text-anchor="middle" fill="#f1f5f9" font-size="12" font-weight="600">5. Critic &amp; Dossier</text>
                <text x="836" y="68" text-anchor="middle" fill="#94a3b8" font-size="10.5" id="dag-lbl-5">100% Grounding</text>
              </g>
            </svg>
          </div>

          <div class="split-grid">
            <div class="surface-card">
              <div class="surface-title">
                <span>Mission Objective &amp; Target Service Code</span>
                <label class="file-drop-label">Upload .py <input type="file" accept=".py,.txt" class="hidden" onchange="loadFileInto(this, 'swarm-code')" /></label>
              </div>
              <input id="swarm-objective" style="width:100%;margin-bottom:10px;" value="Harden release candidate: patch OWASP security flaws, verify AST syntax, compute FinOps savings, and export executive dossier." />
              <div style="display:grid;grid-template-columns:1fr 1fr;gap:10px;margin-bottom:10px;">
                <label class="muted">Monthly Requests
                  <input id="swarm-reqs" type="number" value="350000" style="width:100%;margin-top:4px;" />
                </label>
                <label class="muted">Replaced Frontier Model
                  <select id="swarm-model" style="width:100%;margin-top:4px;">
                    <option value="gpt-4o">gpt-4o</option>
                    <option value="claude-3-5-sonnet">claude-3-5-sonnet</option>
                    <option value="o1-pro">o1-pro</option>
                  </select>
                </label>
              </div>
              <textarea id="swarm-code" rows="9">API_SECRET = "sk-live-payment-99812345"

def get_customer_orders(cursor, customer_id):
    cursor.execute(f"SELECT id, total_usd FROM orders WHERE customer_id = {customer_id}")
    return cursor.fetchall()</textarea>
            </div>

            <div class="surface-card">
              <div class="surface-title">
                <span>Swarm Mission Output</span>
                <div style="display:flex;gap:6px;">
                  <button class="btn-secondary hidden" id="btn-prev-swarm" onclick="previewHtmlArtifact('swarm')">Preview Dossier</button>
                  <button class="btn-emerald hidden" id="btn-dl-swarm" onclick="downloadArtifact('swarm', 'swarm_mission_dossier.html')">Download HTML5</button>
                </div>
              </div>
              <div class="metrics-row hidden" id="swarm-kpis">
                <div class="stat-box"><div class="lbl">Security Score</div><div class="val" id="sw-sec" style="color:var(--emerald)">--</div></div>
                <div class="stat-box"><div class="lbl">Annual Savings</div><div class="val" id="sw-sav" style="color:var(--cyan)">--</div></div>
                <div class="stat-box"><div class="lbl">Critic Grounding</div><div class="val" id="sw-grd" style="color:var(--emerald)">--</div></div>
              </div>
              <div id="swarm-stages-list" class="muted">Launch a Swarm Mission to watch all 5 agents coordinate and compile an executive HTML5 release dossier.</div>
              <div id="swarm-diff-view" class="diff-box hidden" style="margin-top:10px;"></div>
            </div>
          </div>
        </section>

        <!-- VIEW 2: OWASP SECOPS SENTINEL -->
        <section id="view-secops" class="hidden">
          <div class="view-header">
            <div>
              <h2>OWASP SecOps Sentinel &amp; Auto-Patcher</h2>
              <p>Detects hardcoded credentials (CWE-798), SQL injection (CWE-89), RCE/Command injection (CWE-78), unsafe YAML/Pickle, and auto-synthesizes verified patches.</p>
            </div>
            <div style="display:flex;gap:8px;">
              <select id="secops-preset" onchange="applySecOpsPreset()">
                <option value="critical">Preset: Multi-Vector Breach Risk (CWE-798/89/78)</option>
                <option value="deser">Preset: Unsafe YAML + Weak Crypto (CWE-502/327)</option>
              </select>
              <button onclick="runSecOps()">Run OWASP Scan &amp; Auto-Patch</button>
            </div>
          </div>
          <div class="split-grid">
            <div class="surface-card">
              <div class="surface-title">
                <span>Source Code Input</span>
                <label class="file-drop-label">Load Python File <input type="file" accept=".py,.txt" class="hidden" onchange="loadFileInto(this, 'secops-code')" /></label>
              </div>
              <input id="secops-filename" value="payment_gateway.py" style="width:100%;margin-bottom:10px;" />
              <textarea id="secops-code" rows="13">import hashlib
import subprocess
import yaml

STRIPE_KEY = "sk-live-secret-token-44882211"

def run_report(cursor, org_id, cli_arg, raw_yaml, token_str):
    cursor.execute(f"SELECT * FROM invoices WHERE org_id = {org_id}")
    digest = hashlib.md5(token_str.encode()).hexdigest()
    cfg = yaml.load(raw_yaml)
    subprocess.run(f"echo {cli_arg}", shell=True)
    return digest, cfg</textarea>
            </div>
            <div class="surface-card">
              <div class="surface-title">
                <span>Security Scorecard &amp; Remediation Diff</span>
                <div style="display:flex;gap:6px;">
                  <button class="btn-secondary hidden" id="btn-prev-secops" onclick="previewHtmlArtifact('secops')">Preview SOC2</button>
                  <button class="btn-emerald hidden" id="btn-dl-secops" onclick="downloadArtifact('secops', 'secops_audit_certificate.html')">Download Cert</button>
                </div>
              </div>
              <div id="secops-metrics" class="metrics-row hidden">
                <div class="stat-box"><div class="lbl">Before Patch</div><div class="val" id="sec-before" style="color:var(--rose)">--</div></div>
                <div class="stat-box"><div class="lbl">After Patch</div><div class="val" id="sec-after" style="color:var(--emerald)">--</div></div>
                <div class="stat-box"><div class="lbl">Defects Fixed</div><div class="val" id="sec-count" style="color:var(--cyan)">--</div></div>
              </div>
              <div id="secops-findings" class="muted">Run OWASP Scan to detect CWE vulnerabilities and generate a verified unified diff.</div>
              <div id="secops-diff" class="diff-box hidden" style="margin-top:10px;"></div>
            </div>
          </div>
        </section>

        <!-- VIEW 3: CODE DOCTOR -->
        <section id="view-code" class="hidden">
          <div class="view-header">
            <div>
              <h2>Autonomous Python Code Doctor</h2>
              <p>Inspects AST defects, executes isolated pytest sandboxes, iteratively patches code, and generates a PR-ready diff.</p>
            </div>
            <div style="display:flex;gap:8px;">
              <select id="code-preset" onchange="applyCodePreset()">
                <option value="discount">Preset: Division-by-Zero &amp; Boundary Validation</option>
                <option value="mean">Preset: Empty Collection Statistics Crash</option>
              </select>
              <button onclick="runCodeDoctor()">Auto-Heal &amp; Verify Pytest</button>
            </div>
          </div>
          <div class="split-grid">
            <div class="surface-card">
              <div class="surface-title"><span>Buggy Module (`custom_module.py`)</span><label class="file-drop-label">Load .py <input type="file" accept=".py" class="hidden" onchange="loadFileInto(this, 'doc-code')" /></label></div>
              <textarea id="doc-code" rows="6">def effective_discount_pct(original_price: float, paid_price: float) -> float:
    return round(((original_price - paid_price) / original_price) * 100.0, 2)

def apply_discount(amount: float, discount_pct: float) -> float:
    return round(amount * (1.0 - discount_pct / 100.0), 2)</textarea>
              <div class="surface-title" style="margin-top:12px;"><span>Pytest Verification Suite</span></div>
              <textarea id="doc-test" rows="6">import pytest
from custom_module import apply_discount, effective_discount_pct

def test_zero_price():
    assert effective_discount_pct(0.0, 0.0) == 0.0

def test_invalid_pct():
    with pytest.raises(ValueError):
        apply_discount(100.0, 120.0)</textarea>
            </div>
            <div class="surface-card">
              <div class="surface-title"><span>Verified Unified Diff &amp; Pytest Log</span></div>
              <div id="code-status" class="muted">Click "Auto-Heal &amp; Verify Pytest" to run the LangGraph repair loop inside an isolated pytest sandbox.</div>
              <div id="code-diff-visual" class="diff-box hidden" style="margin-top:10px;"></div>
              <pre id="code-pr-body" class="term hidden" style="margin-top:10px;"></pre>
            </div>
          </div>
        </section>

        <!-- VIEW 4: SRE INCIDENT COMMANDER -->
        <section id="view-sre" class="hidden">
          <div class="view-header">
            <div>
              <h2>SRE Incident Commander &amp; Postmortem</h2>
              <p>Correlates noisy production logs into causal failure cascades, visualizes error signatures, and generates executable kubectl/SQL runbooks.</p>
            </div>
            <button onclick="runSREIncident()">Analyze Incident Cascade</button>
          </div>
          <div class="split-grid">
            <div class="surface-card">
              <div class="surface-title"><span>Production Telemetry &amp; Error Stream</span><label class="file-drop-label">Load .log <input type="file" accept=".log,.txt" class="hidden" onchange="loadFileInto(this, 'sre-logs')" /></label></div>
              <input id="sre-service" value="checkout-api-prod" style="width:100%;margin-bottom:10px;" />
              <textarea id="sre-logs" rows="12">2026-12-10T02:01:02Z INFO healthy baseline latency 110ms
2026-12-10T02:04:11Z ERROR ConnectionPoolExhausted: pg-primary pool saturated at 100/100 latency 1850ms
2026-12-10T02:04:18Z ERROR ConnectionPoolExhausted: checkout worker waiting for db connection latency 2400ms
2026-12-10T02:04:29Z CRITICAL TimeoutError: payment-rpc deadline exceeded 3100ms
2026-12-10T02:04:35Z CRITICAL OOMKilled: pod/checkout-api-prod-7d9f exceeded 512Mi limit
2026-12-10T02:04:41Z ERROR 502 Bad Gateway: ingress upstream health check failing</textarea>
            </div>
            <div class="surface-card">
              <div class="surface-title">
                <span>Root Cause &amp; Remediation Runbook</span>
                <div style="display:flex;gap:6px;">
                  <button class="btn-secondary hidden" id="btn-prev-sre" onclick="previewHtmlArtifact('sre')">Preview Postmortem</button>
                  <button class="btn-emerald hidden" id="btn-dl-sre" onclick="downloadArtifact('sre', 'sre_postmortem_report.html')">Download HTML</button>
                </div>
              </div>
              <div id="sre-kpis" class="metrics-row hidden">
                <div class="stat-box"><div class="lbl">Peak p99 Latency</div><div class="val" id="sre-p99" style="color:var(--rose)">--</div></div>
                <div class="stat-box"><div class="lbl">AI MTTR Estimate</div><div class="val" id="sre-mttr" style="color:var(--emerald)">--</div></div>
                <div class="stat-box"><div class="lbl">MTTR Reduction</div><div class="val" id="sre-red" style="color:var(--cyan)">--</div></div>
              </div>
              <div id="sre-root" class="muted">Submit production logs to reconstruct the failure cascade and extract kubectl/SQL remediation commands.</div>
              <img id="sre-chart" class="chart-frame hidden" alt="SRE Incident Error Chart" />
              <div id="sre-runbook" style="margin-top:10px;"></div>
            </div>
          </div>
        </section>

        <!-- VIEW 5: WHITE-LABEL CSV TO BI -->
        <section id="view-bi" class="hidden">
          <div class="view-header">
            <div>
              <h2>White-Label CSV → BI Studio</h2>
              <p>Transforms client CSV exports via self-healing SQLite queries and renders branded HTML5 executive reports.</p>
            </div>
            <button onclick="runCSVReport()">Generate White-Label BI Report</button>
          </div>
          <div class="split-grid">
            <div class="surface-card">
              <div class="surface-title"><span>CSV Data &amp; Agency Branding</span><label class="file-drop-label">Upload .csv <input type="file" accept=".csv,.txt" class="hidden" onchange="loadFileInto(this, 'bi-csv')" /></label></div>
              <div style="display:grid;grid-template-columns:1fr 1fr;gap:10px;margin-bottom:10px;">
                <input id="bi-agency" value="Apex AI Consulting" placeholder="Agency Brand Name" />
                <input id="bi-client" value="Northstar Retail" placeholder="Client Company" />
              </div>
              <div style="display:grid;grid-template-columns:1fr 90px;gap:10px;margin-bottom:10px;">
                <input id="bi-question" value="Compare total revenue and average orders by region" />
                <input id="bi-color" type="color" value="#06b6d4" style="width:100%;height:34px;padding:2px;" />
              </div>
              <textarea id="bi-csv" rows="9">region,channel,revenue_usd,orders
North America,Enterprise,142500,48
Europe,Enterprise,98400,36
APAC,Self-Serve,76200,190
North America,Self-Serve,64800,155
LATAM,Partner,41900,62</textarea>
            </div>
            <div class="surface-card">
              <div class="surface-title">
                <span>Client BI Deliverable</span>
                <div style="display:flex;gap:6px;">
                  <button class="btn-secondary hidden" id="btn-prev-bi" onclick="previewHtmlArtifact('bi')">Preview Client HTML</button>
                  <button class="btn-emerald hidden" id="btn-dl-bi" onclick="downloadArtifact('bi', 'whitelabel_bi_report.html')">Download HTML</button>
                </div>
              </div>
              <div id="bi-status" class="muted">Generate a report to inspect SQL self-healing telemetry, Matplotlib charts, and aggregated KPI rows.</div>
              <img id="bi-chart" class="chart-frame hidden" alt="White-Label BI Chart" />
              <div id="bi-table-wrap" style="overflow-x:auto;"></div>
            </div>
          </div>
        </section>

        <!-- VIEW 6: CONTRACT REDLINE NEGOTIATOR -->
        <section id="view-legal" class="hidden">
          <div class="view-header">
            <div>
              <h2>B2B Contract Redline Negotiator</h2>
              <p>Audits MSAs and SaaS agreements for uncapped liability, background IP grabs, Net-90 traps, and AI training clauses — synthesizing counter-redlines.</p>
            </div>
            <button onclick="runContractRedline()">Audit &amp; Redline Contract</button>
          </div>
          <div class="split-grid">
            <div class="surface-card">
              <div class="surface-title"><span>Incoming Vendor / Client Agreement</span><label class="file-drop-label">Load .txt <input type="file" accept=".txt,.md" class="hidden" onchange="loadFileInto(this, 'legal-text')" /></label></div>
              <input id="legal-counterparty" value="OmniCorp Procurement LLC" style="width:100%;margin-bottom:10px;" />
              <textarea id="legal-text" rows="12">1. Liability: Vendor agrees to unlimited liability and shall indemnify Customer against all claims without limit.
2. Intellectual Property: Provider assigns all past and future IP including all pre-existing intellectual property created prior to this SOW.
3. AI Data Rights: Customer grants Vendor a perpetual license to customer data to train foundation models.
4. Term & Renewal: Agreement shall automatically renew for successive 3-year terms unless 90 days prior written notice is given.
5. Payment: Invoices are payable Net 90 and Customer may withhold payment at sole discretion.</textarea>
            </div>
            <div class="surface-card">
              <div class="surface-title">
                <span>Risk Score &amp; Counter-Redlines</span>
                <div style="display:flex;gap:6px;">
                  <button class="btn-secondary hidden" id="btn-prev-legal" onclick="previewHtmlArtifact('legal')">Preview Dossier</button>
                  <button class="btn-emerald hidden" id="btn-dl-legal" onclick="downloadArtifact('legal', 'contract_redline_dossier.html')">Download HTML</button>
                </div>
              </div>
              <div id="legal-kpis" class="metrics-row hidden">
                <div class="stat-box"><div class="lbl">Risk Score</div><div class="val" id="leg-score" style="color:var(--rose)">--</div></div>
                <div class="stat-box"><div class="lbl">Risk Level</div><div class="val" id="leg-lvl" style="color:var(--amber)">--</div></div>
                <div class="stat-box"><div class="lbl">Clauses Redlined</div><div class="val" id="leg-cnt" style="color:var(--emerald)">--</div></div>
              </div>
              <div id="legal-clauses" class="muted">Click "Audit &amp; Redline Contract" to flag predatory clauses and generate protective counter-language.</div>
            </div>
          </div>
        </section>

        <!-- VIEW 7: FINOPS LLM ARBITRAGE ARCHITECT -->
        <section id="view-finops" class="hidden">
          <div class="view-header">
            <div>
              <h2>FinOps Cloud &amp; LLM Arbitrage Architect</h2>
              <p>Models monthly/annual cloud inference ROI by offloading 92% of traffic from frontier APIs to AgentOps semantic cache and zero-cost local models.</p>
            </div>
            <button onclick="runFinOpsArbitrage()">Calculate CFO Savings Model</button>
          </div>
          <div class="split-grid">
            <div class="surface-card">
              <div class="surface-title"><span>Enterprise Inference Workload Profile</span></div>
              <div style="display:grid;grid-template-columns:1fr 1fr;gap:10px;margin-bottom:10px;">
                <label class="muted">Client Organization
                  <input id="fin-client" value="Acme Global FinTech" style="width:100%;margin-top:4px;" />
                </label>
                <label class="muted">Current Commercial Model
                  <select id="fin-model" style="width:100%;margin-top:4px;">
                    <option value="gpt-4o">gpt-4o ($2.50 / $10.00 per 1M)</option>
                    <option value="claude-3-5-sonnet">claude-3-5-sonnet ($3.00 / $15.00 per 1M)</option>
                    <option value="o1-pro">o1-pro ($15.00 / $60.00 per 1M)</option>
                    <option value="gemini-1.5-pro">gemini-1.5-pro ($1.25 / $5.00 per 1M)</option>
                  </select>
                </label>
              </div>
              <div style="display:grid;grid-template-columns:1fr 1fr;gap:10px;margin-bottom:10px;">
                <label class="muted">Monthly API Requests
                  <input id="fin-reqs" type="number" value="500000" style="width:100%;margin-top:4px;" />
                </label>
                <label class="muted">Semantic Cache Hit Ratio: <strong id="fin-cache-lbl">28%</strong>
                  <input id="fin-cache" type="range" min="10" max="60" value="28" oninput="document.getElementById('fin-cache-lbl').textContent=this.value+'%'" style="width:100%;margin-top:8px;" />
                </label>
              </div>
              <div style="display:grid;grid-template-columns:1fr 1fr;gap:10px;">
                <label class="muted">Avg Input Tokens / Req
                  <input id="fin-in" type="number" value="2200" style="width:100%;margin-top:4px;" />
                </label>
                <label class="muted">Avg Output Tokens / Req
                  <input id="fin-out" type="number" value="750" style="width:100%;margin-top:4px;" />
                </label>
              </div>
            </div>
            <div class="surface-card">
              <div class="surface-title">
                <span>Boardroom ROI &amp; Tier Waterfall</span>
                <div style="display:flex;gap:6px;">
                  <button class="btn-secondary hidden" id="btn-prev-finops" onclick="previewHtmlArtifact('finops')">Preview Proposal</button>
                  <button class="btn-emerald hidden" id="btn-dl-finops" onclick="downloadArtifact('finops', 'finops_cfo_proposal.html')">Download HTML</button>
                </div>
              </div>
              <div id="fin-kpis" class="metrics-row hidden">
                <div class="stat-box"><div class="lbl">Status Quo / Mo</div><div class="val" id="fin-cur" style="color:var(--rose)">--</div></div>
                <div class="stat-box"><div class="lbl">AgentOps / Mo</div><div class="val" id="fin-opt" style="color:var(--cyan)">--</div></div>
                <div class="stat-box"><div class="lbl">Annual Savings</div><div class="val" id="fin-ann" style="color:var(--emerald)">--</div></div>
              </div>
              <div id="fin-status" class="muted">Configure workload parameters and run simulation to generate a Matplotlib savings chart and CFO proposal.</div>
              <img id="fin-chart" class="chart-frame hidden" alt="FinOps Arbitrage Chart" />
              <div id="fin-table"></div>
            </div>
          </div>
        </section>

        <!-- VIEW 8: ADVERSARIAL CITATION AUDITOR -->
        <section id="view-audit" class="hidden">
          <div class="view-header">
            <div>
              <h2>Adversarial Citation &amp; Hallucination Guard</h2>
              <p>Ranks documents via BM25, synthesizes cited findings, and prunes any unsupported claims before certification.</p>
            </div>
            <button onclick="runCitationAudit()">Run Grounding Audit</button>
          </div>
          <div class="split-grid">
            <div class="surface-card">
              <div class="surface-title"><span>Policy / Knowledge Corpus Input</span></div>
              <input id="audit-query" style="width:100%;margin-bottom:10px;" value="Verify compliance grounding, LangGraph bounded retries, and MCP tool security" />
              <input id="audit-title" style="width:100%;margin-bottom:10px;" value="Enterprise AI Governance Standard" />
              <textarea id="audit-doc" rows="7">All autonomous code repair pipelines must enforce bounded retry limits such as max_iterations=3 and run inside isolated sandboxes. Database analytics tools must only allow read-only SELECT or PRAGMA queries via Model Context Protocol adapters.</textarea>
              <label class="inline-lbl" style="margin-top:10px;"><input type="checkbox" id="audit-inject" checked /> Inject synthetic hallucination to test critic pruning</label>
            </div>
            <div class="surface-card">
              <div class="surface-title">
                <span>Adversarial Verification Scorecard</span>
                <div style="display:flex;gap:6px;">
                  <button class="btn-secondary hidden" id="btn-prev-cert" onclick="previewHtmlArtifact('cert')">Preview Cert</button>
                  <button class="btn-emerald hidden" id="btn-dl-cert" onclick="downloadArtifact('cert', 'citation_audit_certificate.html')">Download HTML</button>
                </div>
              </div>
              <div id="audit-summary" class="muted">Run Grounding Audit to inspect lexical overlap verification and hallucination pruning metrics.</div>
              <pre id="audit-output" class="term hidden" style="margin-top:10px;"></pre>
            </div>
          </div>
        </section>

        <!-- VIEW 9: FASTMCP 10-TOOL PLAYGROUND & SAAS BILLING -->
        <section id="view-hub" class="hidden">
          <div class="view-header">
            <div>
              <h2>FastMCP 10-Tool Playground &amp; SaaS Revenue Engine</h2>
              <p>Invoke any of the 10 live FastMCP tools over HTTP or test Stripe / LemonSqueezy checkout &amp; webhook subscription upgrades.</p>
            </div>
            <button class="btn-secondary" onclick="loadMcpTools()">Refresh MCP Tools</button>
          </div>

          <div class="tier-grid">
            <div class="surface-card">
              <div class="muted">Starter Tier</div>
              <div style="font-size:24px;font-weight:700;margin:4px 0;">$0 <span class="muted">/mo</span></div>
              <p class="muted">5 Monthly Credits · Standard Reports</p>
              <button class="btn-secondary" onclick="simulateUpgrade('FREE')">Reset Tenant to Free</button>
            </div>
            <div class="surface-card">
              <div class="badge badge-cyan">INDIE / BUILDER</div>
              <div style="font-size:24px;font-weight:700;margin:6px 0 4px;">$49 <span class="muted">/mo</span></div>
              <p class="muted">250 Credits · All 8 Agents · BYOK Routing</p>
              <div style="display:flex;gap:6px;flex-wrap:wrap;">
                <button onclick="startCheckout('PRO', 'stripe')">Stripe</button>
                <button class="btn-emerald" onclick="simulateUpgrade('PRO')">Simulate Paid Webhook</button>
              </div>
            </div>
            <div class="surface-card">
              <div class="badge badge-emerald">B2B AGENCY WHITE-LABEL</div>
              <div style="font-size:24px;font-weight:700;margin:6px 0 4px;">$149 <span class="muted">/mo</span></div>
              <p class="muted">2,000 Credits · Custom Client Branding · Unlimited BYOK</p>
              <div style="display:flex;gap:6px;flex-wrap:wrap;">
                <button onclick="startCheckout('AGENCY', 'lemonsqueezy')">LemonSqueezy</button>
                <button class="btn-emerald" onclick="simulateUpgrade('AGENCY')">Simulate Paid Webhook</button>
              </div>
            </div>
          </div>

          <div class="split-grid">
            <div class="surface-card">
              <div class="surface-title"><span>Live FastMCP 10-Tool Playground (`/mcp/invoke`)</span><span class="badge badge-cyan" id="mcp-count-badge">10 TOOLS</span></div>
              <select id="mcp-tool-select" style="width:100%;margin-bottom:8px;" onchange="populateMcpArgs()"></select>
              <div id="mcp-tool-desc" class="muted" style="margin-bottom:8px;"></div>
              <textarea id="mcp-tool-args" rows="6"></textarea>
              <button style="margin-top:10px;" onclick="invokeMcpTool()">Invoke FastMCP Tool</button>
              <pre id="mcp-tool-out" class="term hidden" style="margin-top:10px;"></pre>
            </div>
            <div class="surface-card">
              <div class="surface-title"><span>Stripe / LemonSqueezy Revenue Ledger</span></div>
              <pre id="billing-ledger" class="term"></pre>
            </div>
          </div>
        </section>
      </main>

      <!-- RIGHT TELEMETRY INSPECTOR -->
      <aside class="inspector-pane" aria-label="Execution Trace Waterfall">
        <div class="surface-title" style="margin:0;">
          <span>Execution Trace Waterfall</span>
          <span class="badge badge-emerald" id="trace-cost-badge">$0.00 COGS</span>
        </div>
        <div class="muted" id="trace-header-info">Run any agent or Swarm mission to inspect millisecond-level LangGraph &amp; FastMCP span timings.</div>
        <div id="trace-spans"></div>
        <div class="surface-card" style="padding:12px;">
          <div class="kpi-label">Routing Telemetry</div>
          <div id="trace-routing" class="muted" style="margin-top:6px;font-family:var(--font-mono);font-size:11px;">Waiting for telemetry...</div>
        </div>
      </aside>
    </div>
  </div>

  <!-- LIVE SANDBOXED DELIVERABLE PREVIEW MODAL -->
  <div id="preview-modal" class="modal-backdrop hidden">
    <div class="modal-sheet">
      <div class="modal-bar">
        <strong id="preview-title">White-Label Client Deliverable Preview</strong>
        <button class="btn-secondary" onclick="closePreviewModal()">Close Preview</button>
      </div>
      <iframe id="preview-frame" sandbox="allow-same-origin" title="Generated Deliverable HTML5 Preview"></iframe>
    </div>
  </div>

  <script>
    const htmlArtifacts = { swarm: "", secops: "", sre: "", bi: "", legal: "", finops: "", cert: "" };
    let totalSavedUsd = 0;
    const mcpPresets = {
      scan_code_security_owasp: { source_code: 'TOKEN = "sk-demo-99999999"\ndef q(cur, x): cur.execute(f"SELECT * FROM t WHERE id={x}")' },
      analyze_contract_clauses: { contract_text: "Vendor accepts unlimited liability. Agreement shall automatically renew for successive years unless 90 days prior written notice." },
      correlate_sre_incident_logs: { log_text: "ERROR ConnectionPoolExhausted 2100ms\nCRITICAL OOMKilled pod/api" },
      simulate_finops_arbitrage: { monthly_requests: 300000, avg_input_tokens: 1800, avg_output_tokens: 600, current_model: "gpt-4o", cache_hit_ratio: 0.30 },
      inspect_python_ast: { source_code: "def avg(vals, acc=[]):\n    return sum(vals) / len(vals)\n" },
      search_research_corpus: { query: "LangGraph cyclic verification FastMCP", top_k: 3 },
      verify_claim_grounding: { claim: "Cyclic graphs enable bounded retry loops [DOC-01].", source_docs: [{ doc_id: "DOC-01", title: "LangGraph", content: "Cyclic graphs enable retry loops" }] }
    };

    function escapeHtml(s) {
      return String(s ?? "")
        .replace(/&/g, "&amp;")
        .replace(/</g, "&lt;")
        .replace(/>/g, "&gt;")
        .replace(/"/g, "&quot;");
    }

    function activeKey() { return document.getElementById("tenant-select").value; }
    function byokPayload() {
      return {
        api_key: activeKey(),
        byok_provider: document.getElementById("byok-provider").value || null,
        byok_api_key: document.getElementById("byok-key").value || null
      };
    }

    function switchView(view) {
      const views = ["swarm", "secops", "code", "sre", "bi", "legal", "finops", "audit", "hub"];
      views.forEach(v => {
        document.getElementById("view-" + v).classList.toggle("hidden", v !== view);
        document.getElementById("nav-" + v).classList.toggle("active", v === view);
      });
    }

    document.addEventListener("keydown", (ev) => {
      if (["INPUT", "TEXTAREA", "SELECT"].includes(document.activeElement?.tagName)) return;
      const map = { "1": "swarm", "2": "secops", "3": "code", "4": "sre", "5": "bi", "6": "legal", "7": "finops", "8": "audit", "9": "hub" };
      if (map[ev.key]) switchView(map[ev.key]);
    });

    function loadFileInto(inputEl, targetId) {
      const file = inputEl.files?.[0];
      if (!file) return;
      const reader = new FileReader();
      reader.onload = () => { document.getElementById(targetId).value = String(reader.result || ""); };
      reader.readAsText(file);
    }

    function renderDiffHtml(diffText) {
      if (!diffText || !diffText.trim()) return "<span class='diff-ctx'># Zero changes required.</span>";
      return diffText.split("\n").map(line => {
        const safe = escapeHtml(line);
        if (line.startsWith("+++") || line.startsWith("---") || line.startsWith("@@")) return `<span class="diff-hdr">${safe}</span>`;
        if (line.startsWith("+")) return `<span class="diff-add">${safe}</span>`;
        if (line.startsWith("-")) return `<span class="diff-del">${safe}</span>`;
        return `<span class="diff-ctx">${safe}</span>`;
      }).join("");
    }

    function renderTraceInspector(trace, routing) {
      if (routing) {
        totalSavedUsd += Number(routing.cost_saved_usd || 0);
        document.getElementById("kpi-saved").textContent = "$" + totalSavedUsd.toFixed(4);
        document.getElementById("trace-routing").innerHTML =
          `Domain: ${escapeHtml(routing.domain)}<br/>Tier: ${escapeHtml(routing.selected_provider)}<br/>Complexity: ${escapeHtml(routing.complexity)}<br/>Saved: $${Number(routing.cost_saved_usd || 0).toFixed(4)}`;
      }
      if (!trace || !Array.isArray(trace.spans)) return;
      document.getElementById("trace-header-info").textContent =
        `${trace.agent_name} · ${trace.spans.length} spans · ${trace.total_duration_ms} ms total`;
      const maxSpan = Math.max(1, ...trace.spans.map(s => Number(s.duration_ms || 0)));
      document.getElementById("trace-spans").innerHTML = trace.spans.map(s => {
        const pct = Math.max(8, Math.round((Number(s.duration_ms || 0) / maxSpan) * 100));
        return `<div class="span-row">
          <div class="span-meta"><span>${escapeHtml(s.name)}</span><span>${s.duration_ms} ms</span></div>
          <div class="span-track"><div class="span-fill" style="width:${pct}%"></div></div>
        </div>`;
      }).join("");
    }

    function showPaywall(msg) {
      document.getElementById("paywall-msg").textContent = msg;
      document.getElementById("paywall-box").classList.remove("hidden");
    }
    function clearPaywall() { document.getElementById("paywall-box").classList.add("hidden"); }

    function previewHtmlArtifact(key) {
      const content = htmlArtifacts[key];
      if (!content) return;
      document.getElementById("preview-frame").srcdoc = content;
      document.getElementById("preview-modal").classList.remove("hidden");
    }
    function closePreviewModal() { document.getElementById("preview-modal").classList.add("hidden"); }
    function downloadArtifact(key, filename) {
      const content = htmlArtifacts[key];
      if (!content) return;
      const blob = new Blob([content], { type: "text/html" });
      const a = document.createElement("a");
      a.href = URL.createObjectURL(blob);
      a.download = filename;
      a.click();
    }

    async function refreshStatus() {
      const res = await fetch("/billing/status");
      const data = await res.json();
      document.getElementById("kpi-mrr").textContent = "$" + data.active_mrr_usd + "/mo";
      const cur = data.tenants.find(t => t.api_key === activeKey()) || data.tenants[0];
      document.getElementById("kpi-credits").textContent = cur.credits_remaining;
      document.getElementById("kpi-wl").textContent = cur.white_label_enabled ? "Unlocked" : "Locked";
      document.getElementById("billing-ledger").textContent = JSON.stringify(data, null, 2);
    }

    function paintDagNodes(color) {
      ["node-router", "node-secops", "node-code", "node-finops", "node-critic"].forEach(id => {
        const rect = document.querySelector(`#${id} rect`);
        if (rect) rect.setAttribute("stroke", color);
      });
    }

    function applySwarmPreset() {
      const p = document.getElementById("swarm-preset").value;
      if (p === "devops") {
        document.getElementById("swarm-objective").value = "Audit CI runner subprocess safety, verify Python AST, and cut LLM ops spend.";
        document.getElementById("swarm-code").value = 'import subprocess, yaml\nGITHUB_TOKEN = "ghp_secret99887766"\ndef deploy(env_name, raw_cfg):\n    cfg = yaml.load(raw_cfg)\n    subprocess.run(f"deploy --env {env_name}", shell=True)\n    return cfg';
      } else {
        document.getElementById("swarm-objective").value = "Harden release candidate: patch OWASP security flaws, verify AST syntax, compute FinOps savings, and export executive dossier.";
        document.getElementById("swarm-code").value = 'API_SECRET = "sk-live-payment-99812345"\n\ndef get_customer_orders(cursor, customer_id):\n    cursor.execute(f"SELECT id, total_usd FROM orders WHERE customer_id = {customer_id}")\n    return cursor.fetchall()';
      }
    }

    async function runSwarmAutopilot() {
      clearPaywall();
      paintDagNodes("#06b6d4");
      document.getElementById("dag-status-badge").textContent = "EXECUTING 5-AGENT DAG...";
      const res = await fetch("/studio/swarm-autopilot", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          mission_objective: document.getElementById("swarm-objective").value,
          source_code: document.getElementById("swarm-code").value,
          monthly_requests: Number(document.getElementById("swarm-reqs").value || 250000),
          current_model: document.getElementById("swarm-model").value,
          ...byokPayload()
        })
      });
      const data = await res.json();
      if (!res.ok) { paintDagNodes("#f43f5e"); showPaywall(data.detail || "Quota exceeded"); return; }

      paintDagNodes("#10b981");
      document.getElementById("dag-status-badge").textContent = "MISSION VERIFIED · 5/5 PASSED";
      htmlArtifacts.swarm = data.executive_dossier_html;
      document.getElementById("btn-prev-swarm").classList.remove("hidden");
      document.getElementById("btn-dl-swarm").classList.remove("hidden");
      document.getElementById("swarm-kpis").classList.remove("hidden");
      document.getElementById("sw-sec").textContent = `${data.security_score_before} → ${data.security_score_after}`;
      document.getElementById("sw-sav").textContent = "$" + Number(data.annual_savings_usd).toLocaleString();
      document.getElementById("sw-grd").textContent = `${(data.grounding_score * 100).toFixed(0)}%`;

      document.getElementById("swarm-stages-list").innerHTML = data.stages.map(s =>
        `<div class="finding-item"><div class="finding-head"><span>${escapeHtml(s.agent_name)}</span><span class="badge badge-emerald">${s.duration_ms} ms</span></div><div class="muted">${escapeHtml(s.summary)}</div></div>`
      ).join("");
      const diffEl = document.getElementById("swarm-diff-view");
      diffEl.innerHTML = renderDiffHtml(data.patch_diff);
      diffEl.classList.remove("hidden");
      renderTraceInspector(data.trace, data.routing);
      refreshStatus();
    }

    function applySecOpsPreset() {
      const p = document.getElementById("secops-preset").value;
      if (p === "deser") {
        document.getElementById("secops-filename").value = "config_loader.py";
        document.getElementById("secops-code").value = 'import hashlib, yaml\ndef parse_user_cfg(raw_yaml, payload_expr, secret):\n    digest = hashlib.sha1(secret.encode()).hexdigest()\n    obj = yaml.load(raw_yaml)\n    parsed = eval(payload_expr)\n    return digest, obj, parsed';
      } else {
        document.getElementById("secops-filename").value = "payment_gateway.py";
        document.getElementById("secops-code").value = 'import hashlib\nimport subprocess\nimport yaml\n\nSTRIPE_KEY = "sk-live-secret-token-44882211"\n\ndef run_report(cursor, org_id, cli_arg, raw_yaml, token_str):\n    cursor.execute(f"SELECT * FROM invoices WHERE org_id = {org_id}")\n    digest = hashlib.md5(token_str.encode()).hexdigest()\n    cfg = yaml.load(raw_yaml)\n    subprocess.run(f"echo {cli_arg}", shell=True)\n    return digest, cfg';
      }
    }

    async function runSecOps() {
      clearPaywall();
      const res = await fetch("/studio/secops-audit", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          filename: document.getElementById("secops-filename").value,
          source_code: document.getElementById("secops-code").value,
          ...byokPayload()
        })
      });
      const data = await res.json();
      if (!res.ok) { showPaywall(data.detail || "Quota exceeded"); return; }

      htmlArtifacts.secops = data.soc2_certificate_html;
      document.getElementById("btn-prev-secops").classList.remove("hidden");
      document.getElementById("btn-dl-secops").classList.remove("hidden");
      document.getElementById("secops-metrics").classList.remove("hidden");
      document.getElementById("sec-before").textContent = data.security_score_before + "/100";
      document.getElementById("sec-after").textContent = data.security_score_after + "/100";
      document.getElementById("sec-count").textContent = data.vulnerability_count;

      document.getElementById("secops-findings").innerHTML = data.findings.map(f =>
        `<div class="finding-item"><div class="finding-head"><span>${escapeHtml(f.cwe_id)} · Line ${f.line}</span><span class="badge ${f.severity === 'CRITICAL' ? 'badge-rose' : 'badge-amber'}">${escapeHtml(f.severity)} · CVSS ${f.cvss_score}</span></div><div class="muted">${escapeHtml(f.remediation)}</div></div>`
      ).join("") || "<span class='badge badge-emerald'>Zero OWASP findings detected.</span>";

      const diffEl = document.getElementById("secops-diff");
      diffEl.innerHTML = renderDiffHtml(data.patch_diff);
      diffEl.classList.remove("hidden");
      renderTraceInspector(data.trace, data.routing);
      refreshStatus();
    }

    function applyCodePreset() {
      const p = document.getElementById("code-preset").value;
      if (p === "mean") {
        document.getElementById("doc-code").value = "def mean_latency(samples: list[float]) -> float:\n    return round(sum(samples) / len(samples), 2)";
        document.getElementById("doc-test").value = "from custom_module import mean_latency\n\ndef test_empty():\n    assert mean_latency([]) == 0.0\n\ndef test_vals():\n    assert mean_latency([10.0, 20.0]) == 15.0";
      } else {
        document.getElementById("doc-code").value = "def effective_discount_pct(original_price: float, paid_price: float) -> float:\n    return round(((original_price - paid_price) / original_price) * 100.0, 2)\n\ndef apply_discount(amount: float, discount_pct: float) -> float:\n    return round(amount * (1.0 - discount_pct / 100.0), 2)";
        document.getElementById("doc-test").value = "import pytest\nfrom custom_module import apply_discount, effective_discount_pct\n\ndef test_zero_price():\n    assert effective_discount_pct(0.0, 0.0) == 0.0\n\ndef test_invalid_pct():\n    with pytest.raises(ValueError):\n        apply_discount(100.0, 120.0)";
      }
    }

    async function runCodeDoctor() {
      clearPaywall();
      document.getElementById("code-status").textContent = "Running AST analysis + pytest verification loop...";
      const res = await fetch("/studio/code-doctor", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          buggy_code: document.getElementById("doc-code").value,
          test_code: document.getElementById("doc-test").value,
          ...byokPayload()
        })
      });
      const data = await res.json();
      if (!res.ok) { showPaywall(data.detail || "Quota exceeded"); return; }
      document.getElementById("code-status").innerHTML =
        `<span class="badge ${data.passed ? 'badge-emerald' : 'badge-rose'}">Passed: ${data.passed}</span> <span class="badge badge-cyan">Iterations: ${data.iterations_taken}</span><div class="muted" style="margin-top:6px;">${escapeHtml(data.root_cause_summary)}</div>`;
      const diffEl = document.getElementById("code-diff-visual");
      diffEl.innerHTML = renderDiffHtml(data.patch_diff);
      diffEl.classList.remove("hidden");
      const prEl = document.getElementById("code-pr-body");
      prEl.textContent = data.final_pytest_output;
      prEl.classList.remove("hidden");
      renderTraceInspector(data.trace, data.routing);
      refreshStatus();
    }

    async function runSREIncident() {
      clearPaywall();
      const res = await fetch("/studio/sre-incident", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          service_name: document.getElementById("sre-service").value,
          log_text: document.getElementById("sre-logs").value,
          ...byokPayload()
        })
      });
      const data = await res.json();
      if (!res.ok) { showPaywall(data.detail || "Quota exceeded"); return; }
      htmlArtifacts.sre = data.postmortem_html;
      document.getElementById("btn-prev-sre").classList.remove("hidden");
      document.getElementById("btn-dl-sre").classList.remove("hidden");
      document.getElementById("sre-kpis").classList.remove("hidden");
      document.getElementById("sre-p99").textContent = data.anomaly_metrics.peak_p99_latency_ms + " ms";
      document.getElementById("sre-mttr").textContent = data.anomaly_metrics.estimated_ai_mttr_min + " min";
      document.getElementById("sre-red").textContent = data.anomaly_metrics.mttr_reduction_pct + "%";
      document.getElementById("sre-root").innerHTML = `<strong>Primary Root Cause:</strong> ${escapeHtml(data.root_cause)}`;
      const img = document.getElementById("sre-chart");
      img.src = data.chart_base64;
      img.classList.remove("hidden");
      document.getElementById("sre-runbook").innerHTML = data.remediation_commands.map(cmd =>
        `<div class="finding-item"><div class="finding-head"><span>Remediation Command</span><span class="badge badge-emerald">RUNBOOK</span></div><code style="font-family:var(--font-mono);font-size:11.5px;color:#34d399;">${escapeHtml(cmd)}</code></div>`
      ).join("");
      renderTraceInspector(data.trace, data.routing);
      refreshStatus();
    }

    async function runCSVReport() {
      clearPaywall();
      document.getElementById("bi-status").textContent = "Ingesting CSV to SQLite & healing schema aliases...";
      const res = await fetch("/studio/csv-report", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          csv_content: document.getElementById("bi-csv").value,
          question: document.getElementById("bi-question").value,
          agency_name: document.getElementById("bi-agency").value,
          client_name: document.getElementById("bi-client").value,
          brand_color: document.getElementById("bi-color").value,
          ...byokPayload()
        })
      });
      const data = await res.json();
      if (!res.ok) { showPaywall(data.detail || "Quota exceeded"); return; }
      htmlArtifacts.bi = data.html_report;
      document.getElementById("btn-prev-bi").classList.remove("hidden");
      document.getElementById("btn-dl-bi").classList.remove("hidden");
      document.getElementById("bi-status").innerHTML =
        `<span class="badge badge-emerald">Healed SQL in ${data.attempts_taken} attempts</span> <span class="badge badge-cyan">${escapeHtml(data.agency_name)}</span>`;
      const img = document.getElementById("bi-chart");
      img.src = data.chart_base64;
      img.classList.remove("hidden");
      if (Array.isArray(data.result_rows) && data.result_rows.length) {
        const cols = data.columns;
        const hdr = cols.map(c => `<th>${escapeHtml(c)}</th>`).join("");
        const rows = data.result_rows.map(r => "<tr>" + cols.map(c => `<td>${escapeHtml(r[c])}</td>`).join("") + "</tr>").join("");
        document.getElementById("bi-table-wrap").innerHTML = `<table><thead><tr>${hdr}</tr></thead><tbody>${rows}</tbody></table>`;
      }
      refreshStatus();
    }

    async function runContractRedline() {
      clearPaywall();
      const res = await fetch("/studio/contract-redline", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          counterparty_name: document.getElementById("legal-counterparty").value,
          contract_text: document.getElementById("legal-text").value,
          ...byokPayload()
        })
      });
      const data = await res.json();
      if (!res.ok) { showPaywall(data.detail || "Quota exceeded"); return; }
      htmlArtifacts.legal = data.html_dossier;
      document.getElementById("btn-prev-legal").classList.remove("hidden");
      document.getElementById("btn-dl-legal").classList.remove("hidden");
      document.getElementById("legal-kpis").classList.remove("hidden");
      document.getElementById("leg-score").textContent = data.overall_risk_score + "/100";
      document.getElementById("leg-lvl").textContent = data.risk_level;
      document.getElementById("leg-cnt").textContent = data.flagged_count;

      document.getElementById("legal-clauses").innerHTML = data.flagged_clauses.map(f =>
        `<div class="finding-item">
          <div class="finding-head"><span>${escapeHtml(f.category)}</span><span class="badge badge-rose">${escapeHtml(f.severity)}</span></div>
          <div style="font-size:11.5px;color:#fda4af;margin-bottom:5px;"><strong>Risk:</strong> ${escapeHtml(f.original_excerpt)}</div>
          <div style="font-size:11.5px;color:#6ee7b7;margin-bottom:4px;"><strong>Counter-Redline:</strong> ${escapeHtml(f.redline_replacement)}</div>
          <div class="muted"><strong>Leverage:</strong> ${escapeHtml(f.negotiation_leverage)}</div>
        </div>`
      ).join("");
      renderTraceInspector(data.trace, data.routing);
      refreshStatus();
    }

    async function runFinOpsArbitrage() {
      clearPaywall();
      const res = await fetch("/studio/finops-arbitrage", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          client_name: document.getElementById("fin-client").value,
          current_model: document.getElementById("fin-model").value,
          monthly_requests: Number(document.getElementById("fin-reqs").value || 250000),
          avg_input_tokens: Number(document.getElementById("fin-in").value || 1800),
          avg_output_tokens: Number(document.getElementById("fin-out").value || 600),
          cache_hit_ratio: Number(document.getElementById("fin-cache").value || 28) / 100.0,
          ...byokPayload()
        })
      });
      const data = await res.json();
      if (!res.ok) { showPaywall(data.detail || "Quota exceeded"); return; }
      htmlArtifacts.finops = data.cfo_proposal_html;
      document.getElementById("btn-prev-finops").classList.remove("hidden");
      document.getElementById("btn-dl-finops").classList.remove("hidden");
      document.getElementById("fin-kpis").classList.remove("hidden");
      document.getElementById("fin-cur").textContent = "$" + Number(data.current_monthly_usd).toLocaleString();
      document.getElementById("fin-opt").textContent = "$" + Number(data.optimized_monthly_usd).toLocaleString();
      document.getElementById("fin-ann").textContent = "$" + Number(data.annual_savings_usd).toLocaleString();
      document.getElementById("fin-status").innerHTML = `<span class="badge badge-emerald">${data.savings_pct}% Inference Spend Reduction</span>`;
      const img = document.getElementById("fin-chart");
      img.src = data.chart_base64;
      img.classList.remove("hidden");
      const tRows = data.tier_allocation.map(t => `<tr><td>${escapeHtml(t.tier)}</td><td>${t.share_pct}%</td><td>$${Number(t.monthly_usd).toFixed(2)}</td></tr>`).join("");
      document.getElementById("fin-table").innerHTML = `<table><thead><tr><th>Tier</th><th>Share</th><th>Spend / Mo</th></tr></thead><tbody>${tRows}</tbody></table>`;
      renderTraceInspector(data.trace, data.routing);
      refreshStatus();
    }

    async function runCitationAudit() {
      clearPaywall();
      const res = await fetch("/studio/citation-audit", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          query: document.getElementById("audit-query").value,
          custom_docs: [{ title: document.getElementById("audit-title").value, content: document.getElementById("audit-doc").value }],
          inject_ungrounded_claim: document.getElementById("audit-inject").checked,
          ...byokPayload()
        })
      });
      const data = await res.json();
      if (!res.ok) { showPaywall(data.detail || "Quota exceeded"); return; }
      htmlArtifacts.cert = data.certificate_html;
      document.getElementById("btn-prev-cert").classList.remove("hidden");
      document.getElementById("btn-dl-cert").classList.remove("hidden");
      const r = data.result;
      document.getElementById("audit-summary").innerHTML =
        `<span class="badge badge-emerald">Grounding: ${(r.grounding_score * 100).toFixed(0)}%</span> <span class="badge badge-amber">Pruned Hallucinations: ${r.rejected_claims_count}</span>`;
      const out = document.getElementById("audit-output");
      out.textContent = r.markdown_report;
      out.classList.remove("hidden");
      renderTraceInspector(r.trace, r.routing);
      refreshStatus();
    }

    let mcpToolCatalog = [];
    async function loadMcpTools() {
      const res = await fetch("/mcp/tools");
      const data = await res.json();
      mcpToolCatalog = data.tools || [];
      document.getElementById("mcp-count-badge").textContent = `${mcpToolCatalog.length} TOOLS`;
      const sel = document.getElementById("mcp-tool-select");
      sel.innerHTML = mcpToolCatalog.map(t => `<option value="${escapeHtml(t.name)}">${escapeHtml(t.name)}</option>`).join("");
      populateMcpArgs();
    }

    function populateMcpArgs() {
      const name = document.getElementById("mcp-tool-select").value;
      const meta = mcpToolCatalog.find(t => t.name === name);
      document.getElementById("mcp-tool-desc").textContent = meta ? meta.description : "";
      document.getElementById("mcp-tool-args").value = JSON.stringify(mcpPresets[name] || {}, null, 2);
    }

    async function invokeMcpTool() {
      const name = document.getElementById("mcp-tool-select").value;
      const args = JSON.parse(document.getElementById("mcp-tool-args").value || "{}");
      const res = await fetch("/mcp/invoke", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ tool_name: name, arguments: args })
      });
      const data = await res.json();
      const out = document.getElementById("mcp-tool-out");
      out.textContent = JSON.stringify(data, null, 2);
      out.classList.remove("hidden");
    }

    function activeTenantId() {
      const k = activeKey();
      return k === "sk_free_demo_01" ? "tenant-free" : (k === "sk_pro_demo_02" ? "tenant-pro" : "tenant-agency");
    }

    async function startCheckout(tier, provider) {
      const res = await fetch("/billing/checkout", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ tenant_id: activeTenantId(), target_tier: tier, payment_provider: provider })
      });
      const data = await res.json();
      document.getElementById("billing-ledger").textContent = "Checkout Session Created:\n" + JSON.stringify(data, null, 2);
    }

    async function simulateUpgrade(tier) {
      clearPaywall();
      await fetch("/billing/webhook", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ tenant_id: activeTenantId(), target_tier: tier, payment_provider: "stripe" })
      });
      await refreshStatus();
    }

    refreshStatus();
    loadMcpTools();
  </script>
</body>
</html>
"""
