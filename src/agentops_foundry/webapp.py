"""Self-contained interactive Commercial SaaS Web UI served by FastAPI at GET /."""

from __future__ import annotations


def get_saas_dashboard_html() -> str:
    """Return the interactive AgentOps Cloud Commercial SaaS web application HTML."""
    return r"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>AgentOps Cloud — Commercial Multi-Agent SaaS Studio</title>
  <style>
    :root {
      --bg: #070d19;
      --card: #0f172a;
      --panel: #131f35;
      --border: #1e293b;
      --fg: #f1f5f9;
      --muted: #94a3b8;
      --primary: #0ea5e9;
      --success: #10b981;
      --warning: #f59e0b;
      --error: #ef4444;
    }
    * { box-sizing: border-box; }
    body { margin: 0; font-family: system-ui, -apple-system, sans-serif; background: var(--bg); color: var(--fg); line-height: 1.5; }
    .wrap { max-width: 1180px; margin: 0 auto; padding: 20px; }
    .topbar { display: flex; flex-wrap: wrap; gap: 14px; align-items: center; justify-content: space-between; background: var(--card); border: 1px solid var(--border); border-radius: 14px; padding: 16px 20px; margin-bottom: 18px; }
    .brand { display: flex; align-items: center; gap: 10px; }
    .pill { font-size: 12px; font-weight: 700; padding: 3px 10px; border-radius: 999px; background: rgba(16,185,129,0.16); color: var(--success); border: 1px solid rgba(16,185,129,0.35); }
    .kpis { display: flex; flex-wrap: wrap; gap: 12px; align-items: center; }
    .kpi { background: var(--panel); border: 1px solid var(--border); border-radius: 10px; padding: 8px 14px; font-size: 12px; }
    .kpi strong { display: block; font-size: 15px; color: var(--primary); }
    .controls { display: flex; flex-wrap: wrap; gap: 10px; align-items: center; background: var(--card); border: 1px solid var(--border); border-radius: 12px; padding: 12px 16px; margin-bottom: 16px; font-size: 13px; }
    select, input, textarea { background: var(--bg); color: var(--fg); border: 1px solid var(--border); border-radius: 8px; padding: 8px 10px; font-size: 13px; font-family: inherit; }
    textarea { font-family: ui-monospace, monospace; width: 100%; resize: vertical; }
    button { background: var(--primary); color: #fff; border: none; border-radius: 8px; padding: 9px 15px; font-size: 13px; font-weight: 600; cursor: pointer; }
    button:hover { opacity: 0.92; }
    button.secondary { background: var(--panel); border: 1px solid var(--border); color: var(--fg); }
    button.success { background: var(--success); }
    .tabs { display: flex; flex-wrap: wrap; gap: 8px; margin-bottom: 16px; border-bottom: 1px solid var(--border); padding-bottom: 10px; }
    .tab-btn { background: transparent; border: 1px solid transparent; color: var(--muted); }
    .tab-btn.active { background: var(--primary); color: #fff; }
    .grid { display: grid; grid-template-columns: 1fr 1fr; gap: 16px; }
    @media (max-width: 860px) { .grid { grid-template-columns: 1fr; } }
    .card { background: var(--card); border: 1px solid var(--border); border-radius: 14px; padding: 18px; }
    .card h2 { margin: 0 0 8px; font-size: 17px; }
    .muted { color: var(--muted); font-size: 13px; }
    .hidden { display: none; }
    pre { background: var(--bg); border: 1px solid var(--border); border-radius: 10px; padding: 12px; font-size: 12px; overflow-x: auto; white-space: pre-wrap; }
    table { width: 100%; border-collapse: collapse; font-size: 12px; margin-top: 10px; }
    th, td { padding: 8px; border-bottom: 1px solid var(--border); text-align: left; }
    th { color: var(--muted); }
    .tier-grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 16px; }
    @media (max-width: 860px) { .tier-grid { grid-template-columns: 1fr; } }
    .paywall-alert { background: rgba(239,68,68,0.12); border: 1px solid var(--error); color: #fecaca; padding: 12px; border-radius: 10px; margin-bottom: 14px; font-size: 13px; }
  </style>
</head>
<body>
  <div class="wrap">
    <div class="topbar">
      <div class="brand">
        <div>
          <div style="display:flex;align-items:center;gap:8px;flex-wrap:wrap;">
            <strong style="font-size:20px;">AgentOps Cloud</strong>
            <span class="pill">100% Gross Margin ($0.00 Owner COGS)</span>
          </div>
          <div class="muted">White-Label BI Studio + Compliance Citation Auditor + Autonomous Code Doctor</div>
        </div>
      </div>
      <div class="kpis">
        <div class="kpi"><span class="muted">Active MRR</span><strong id="mrr-val">$198/mo</strong></div>
        <div class="kpi"><span class="muted">Credits Left</span><strong id="credits-val">2000</strong></div>
        <div class="kpi"><span class="muted">White-Label</span><strong id="wl-val">Unlocked</strong></div>
        <div class="kpi"><span class="muted">Owner API Cost</span><strong style="color:var(--success)">$0.00</strong></div>
      </div>
    </div>

    <div class="controls">
      <label>Active Customer Tier:
        <select id="tenant-select" onchange="refreshStatus()">
          <option value="sk_agency_demo_03">Apex AI Agency ($149/mo · White-Label)</option>
          <option value="sk_pro_demo_02">Growth Builder Pro ($49/mo · BYOK)</option>
          <option value="sk_free_demo_01">Starter Trial Free ($0/mo · 5 Credits)</option>
        </select>
      </label>
      <label>BYOK Provider (Customer Pays LLM):
        <select id="byok-provider">
          <option value="">Built-In Zero-Cost Engine ($0)</option>
          <option value="gemini">Customer Gemini Key (BYOK)</option>
          <option value="openai">Customer OpenAI Key (BYOK)</option>
          <option value="anthropic">Customer Anthropic Key (BYOK)</option>
          <option value="ollama">Local Ollama (Free)</option>
        </select>
      </label>
      <input id="byok-key" type="password" placeholder="Optional customer BYOK API key" style="min-width:210px;" />
      <button class="secondary" onclick="switchTab('billing')">Manage Billing / Upgrade</button>
    </div>

    <div id="paywall-box" class="paywall-alert hidden"></div>

    <div class="tabs">
      <button class="tab-btn active" id="tbtn-bi" onclick="switchTab('bi')">1. White-Label CSV → BI Report ($149/mo)</button>
      <button class="tab-btn" id="tbtn-audit" onclick="switchTab('audit')">2. Citation &amp; Hallucination Auditor ($49+/mo)</button>
      <button class="tab-btn" id="tbtn-code" onclick="switchTab('code')">3. Autonomous Code Doctor ($19+/mo)</button>
      <button class="tab-btn" id="tbtn-billing" onclick="switchTab('billing')">4. SaaS Pricing, Stripe Checkout &amp; Webhooks</button>
    </div>

    <!-- TAB 1: CSV TO BI -->
    <div id="tab-bi" class="grid">
      <div class="card">
        <h2>Upload CSV Data &amp; White-Label Branding</h2>
        <p class="muted">Paste any client CSV. Self-healing SQL catches schema mismatches, computes KPIs, plots charts, and exports a branded HTML client deliverable.</p>
        <div style="display:grid;grid-template-columns:1fr 1fr;gap:10px;margin:10px 0;">
          <input id="bi-agency" value="Apex AI Consulting" placeholder="Your Agency Name" />
          <input id="bi-client" value="Northstar Retail" placeholder="Client Company Name" />
        </div>
        <div style="display:grid;grid-template-columns:1fr 110px;gap:10px;margin-bottom:10px;">
          <input id="bi-question" value="Compare total revenue and average order value by region" />
          <input id="bi-color" type="color" value="#0ea5e9" style="width:100%;height:38px;padding:2px;" />
        </div>
        <textarea id="bi-csv" rows="8">region,channel,revenue_usd,orders
North America,Enterprise,142500,48
Europe,Enterprise,98400,36
APAC,Self-Serve,76200,190
North America,Self-Serve,64800,155
LATAM,Partner,41900,62</textarea>
        <div style="display:flex;gap:10px;margin-top:12px;flex-wrap:wrap;">
          <button onclick="runCSVReport()">Generate Client BI Report (1 Credit)</button>
          <button class="success hidden" id="dl-bi-btn" onclick="downloadLatestBI()">Download White-Label HTML</button>
        </div>
      </div>
      <div class="card">
        <h2>Generated Client Deliverable Preview</h2>
        <div id="bi-status" class="muted">Click "Generate Client BI Report" to run self-healing SQL &amp; Matplotlib rendering.</div>
        <img id="bi-chart" class="hidden" style="width:100%;border-radius:10px;border:1px solid var(--border);margin-top:12px;" />
        <pre id="bi-sql-log" class="hidden" style="margin-top:12px;"></pre>
      </div>
    </div>

    <!-- TAB 2: CITATION AUDITOR -->
    <div id="tab-audit" class="grid hidden">
      <div class="card">
        <h2>Custom Document Citation &amp; Hallucination Auditor</h2>
        <p class="muted">Paste proprietary policy/research text. The adversarial critic audits every synthesized claim and prunes ungrounded hallucinations.</p>
        <input id="audit-query" style="width:100%;margin-bottom:10px;" value="Verify compliance grounding, LangGraph bounded retries, and MCP tool security" />
        <input id="audit-title" style="width:100%;margin-bottom:10px;" value="Internal AI Governance Policy" />
        <textarea id="audit-doc" rows="6">All autonomous code repair pipelines must enforce bounded retry limits such as max_iterations=3 and run inside isolated sandboxes. Database analytics tools must only allow read-only SELECT or PRAGMA queries via Model Context Protocol adapters.</textarea>
        <label style="display:flex;align-items:center;gap:8px;margin-top:10px;font-size:13px;">
          <input type="checkbox" id="audit-inject" checked /> Inject test hallucination to verify adversarial critic catches it
        </label>
        <div style="display:flex;gap:10px;margin-top:12px;">
          <button onclick="runCitationAudit()">Run Grounding Audit (1 Credit)</button>
          <button class="success hidden" id="dl-cert-btn" onclick="downloadLatestCert()">Download Certificate HTML</button>
        </div>
      </div>
      <div class="card">
        <h2>Adversarial Critic Scorecard</h2>
        <div id="audit-summary" class="muted">Run an audit to inspect sentence-level verification scores.</div>
        <pre id="audit-output" class="hidden" style="margin-top:12px;"></pre>
      </div>
    </div>

    <!-- TAB 3: CODE DOCTOR -->
    <div id="tab-code" class="grid hidden">
      <div class="card">
        <h2>Autonomous Python Code Doctor</h2>
        <p class="muted">Paste failing Python module code and pytest tests. Runs inside an isolated sandbox, patches AST defects, and generates a PR summary.</p>
        <label class="muted">Buggy Module (`custom_module.py`)</label>
        <textarea id="doc-code" rows="6">def effective_discount_pct(original_price: float, paid_price: float) -> float:
    return round(((original_price - paid_price) / original_price) * 100.0, 2)

def apply_discount(amount: float, discount_pct: float) -> float:
    return round(amount * (1.0 - discount_pct / 100.0), 2)</textarea>
        <label class="muted" style="display:block;margin-top:8px;">Pytest Verification Suite</label>
        <textarea id="doc-test" rows="6">import pytest
from custom_module import apply_discount, effective_discount_pct

def test_zero_price():
    assert effective_discount_pct(0.0, 0.0) == 0.0

def test_invalid_pct():
    with pytest.raises(ValueError):
        apply_discount(100.0, 120.0)</textarea>
        <button style="margin-top:12px;" onclick="runCodeDoctor()">Auto-Heal &amp; Generate PR Diff (1 Credit)</button>
      </div>
      <div class="card">
        <h2>Verified Patch Diff &amp; Pytest Output</h2>
        <div id="code-status" class="muted">Click "Auto-Heal" to run AST analysis + iterative pytest repair.</div>
        <pre id="code-diff" class="hidden" style="margin-top:12px;"></pre>
      </div>
    </div>

    <!-- TAB 4: PRICING & CHECKOUT -->
    <div id="tab-billing" class="hidden">
      <div class="tier-grid">
        <div class="card">
          <div class="muted">Starter</div>
          <h2 style="font-size:26px;margin:4px 0;">$0 <span class="muted">/mo</span></h2>
          <p class="muted">5 Monthly Credits · Standard Branding</p>
          <button class="secondary" onclick="simulateUpgrade('FREE')">Reset to Free</button>
        </div>
        <div class="card" style="border-color:var(--primary);">
          <div style="color:var(--primary);font-size:12px;font-weight:700;">MOST POPULAR · INDIE / BUILDER</div>
          <h2 style="font-size:26px;margin:4px 0;">$49 <span class="muted">/mo</span></h2>
          <p class="muted">250 Monthly Credits · Custom Uploads · BYOK Zero-COGS</p>
          <div style="display:flex;gap:8px;flex-wrap:wrap;">
            <button onclick="startCheckout('PRO', 'stripe')">Stripe Checkout</button>
            <button class="success" onclick="simulateUpgrade('PRO')">Simulate Paid Webhook</button>
          </div>
        </div>
        <div class="card" style="border-color:var(--success);">
          <div style="color:var(--success);font-size:12px;font-weight:700;">HIGH MARGIN · B2B AGENCY</div>
          <h2 style="font-size:26px;margin:4px 0;">$149 <span class="muted">/mo</span></h2>
          <p class="muted">2,000 Credits · White-Label Client HTML Reports · Unlimited BYOK</p>
          <div style="display:flex;gap:8px;flex-wrap:wrap;">
            <button onclick="startCheckout('AGENCY', 'lemonsqueezy')">LemonSqueezy Checkout</button>
            <button class="success" onclick="simulateUpgrade('AGENCY')">Simulate Paid Webhook</button>
          </div>
        </div>
      </div>
      <div class="card" style="margin-top:16px;">
        <h2>Live Stripe / LemonSqueezy Webhook &amp; Revenue Ledger</h2>
        <pre id="billing-ledger"></pre>
      </div>
    </div>
  </div>

  <script>
    let latestBIHtml = "";
    let latestCertHtml = "";

    function activeKey() { return document.getElementById("tenant-select").value; }

    function switchTab(tab) {
      ["bi", "audit", "code", "billing"].forEach(t => {
        document.getElementById("tab-" + t).classList.toggle("hidden", t !== tab);
        document.getElementById("tbtn-" + t).classList.toggle("active", t === tab);
      });
    }

    function showPaywall(msg) {
      const box = document.getElementById("paywall-box");
      box.textContent = msg + " — Switch to Pricing tab to upgrade via Stripe/LemonSqueezy webhook.";
      box.classList.remove("hidden");
    }

    function clearPaywall() { document.getElementById("paywall-box").classList.add("hidden"); }

    async function refreshStatus() {
      const res = await fetch("/billing/status");
      const data = await res.json();
      document.getElementById("mrr-val").textContent = "$" + data.active_mrr_usd + "/mo";
      const current = data.tenants.find(t => t.api_key === activeKey()) || data.tenants[0];
      document.getElementById("credits-val").textContent = current.credits_remaining;
      document.getElementById("wl-val").textContent = current.white_label_enabled ? "Unlocked" : "Locked";
      document.getElementById("billing-ledger").textContent = JSON.stringify(data, null, 2);
    }

    async function runCSVReport() {
      clearPaywall();
      document.getElementById("bi-status").textContent = "Running self-healing SQL & Matplotlib...";
      const res = await fetch("/studio/csv-report", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          csv_content: document.getElementById("bi-csv").value,
          question: document.getElementById("bi-question").value,
          agency_name: document.getElementById("bi-agency").value,
          client_name: document.getElementById("bi-client").value,
          brand_color: document.getElementById("bi-color").value,
          api_key: activeKey(),
          byok_provider: document.getElementById("byok-provider").value || null,
          byok_api_key: document.getElementById("byok-key").value || null
        })
      });
      const data = await res.json();
      if (!res.ok) { showPaywall(data.detail || "Quota exceeded"); return; }
      latestBIHtml = data.html_report;
      document.getElementById("dl-bi-btn").classList.remove("hidden");
      document.getElementById("bi-status").innerHTML =
        `<strong>Brand:</strong> ${data.agency_name} | <strong>Attempts:</strong> ${data.attempts_taken} (healed=${data.healed_from_error}) | <strong>Saved:</strong> ${data.html_report_path}`;
      const img = document.getElementById("bi-chart");
      img.src = data.chart_base64;
      img.classList.remove("hidden");
      const log = document.getElementById("bi-sql-log");
      log.textContent = "Healed SQL:\n" + data.healed_sql + "\n\nAttempt History:\n" + JSON.stringify(data.attempt_history, null, 2);
      log.classList.remove("hidden");
      refreshStatus();
    }

    function downloadHtml(filename, content) {
      const blob = new Blob([content], { type: "text/html" });
      const a = document.createElement("a");
      a.href = URL.createObjectURL(blob);
      a.download = filename;
      a.click();
    }

    function downloadLatestBI() { if (latestBIHtml) downloadHtml("whitelabel_bi_report.html", latestBIHtml); }
    function downloadLatestCert() { if (latestCertHtml) downloadHtml("citation_audit_certificate.html", latestCertHtml); }

    async function runCitationAudit() {
      clearPaywall();
      document.getElementById("audit-summary").textContent = "Running adversarial critic loop...";
      const res = await fetch("/studio/citation-audit", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          query: document.getElementById("audit-query").value,
          custom_docs: [{ title: document.getElementById("audit-title").value, content: document.getElementById("audit-doc").value }],
          inject_ungrounded_claim: document.getElementById("audit-inject").checked,
          agency_name: document.getElementById("bi-agency").value,
          client_name: document.getElementById("bi-client").value,
          api_key: activeKey(),
          byok_provider: document.getElementById("byok-provider").value || null,
          byok_api_key: document.getElementById("byok-key").value || null
        })
      });
      const data = await res.json();
      if (!res.ok) { showPaywall(data.detail || "Quota exceeded"); return; }
      latestCertHtml = data.certificate_html;
      document.getElementById("dl-cert-btn").classList.remove("hidden");
      const r = data.result;
      document.getElementById("audit-summary").innerHTML =
        `<strong>Grounding Score:</strong> ${(r.grounding_score * 100).toFixed(0)}% | <strong>Ungrounded Claims Pruned:</strong> ${r.rejected_claims_count} | <strong>Revisions:</strong> ${r.revisions_taken}`;
      const out = document.getElementById("audit-output");
      out.textContent = r.markdown_report;
      out.classList.remove("hidden");
      refreshStatus();
    }

    async function runCodeDoctor() {
      clearPaywall();
      document.getElementById("code-status").textContent = "Running AST inspection + pytest repair loop...";
      const res = await fetch("/studio/code-doctor", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          buggy_code: document.getElementById("doc-code").value,
          test_code: document.getElementById("doc-test").value,
          api_key: activeKey(),
          byok_provider: document.getElementById("byok-provider").value || null,
          byok_api_key: document.getElementById("byok-key").value || null
        })
      });
      const data = await res.json();
      if (!res.ok) { showPaywall(data.detail || "Quota exceeded"); return; }
      document.getElementById("code-status").innerHTML =
        `<strong>Passed:</strong> ${data.passed} | <strong>Iterations:</strong> ${data.iterations_taken} | <strong>Root Cause:</strong> ${data.root_cause_summary}`;
      const pre = document.getElementById("code-diff");
      pre.textContent = data.pr_markdown_body;
      pre.classList.remove("hidden");
      refreshStatus();
    }

    async function startCheckout(tier, provider) {
      const tenantId = activeKey() === "sk_free_demo_01" ? "tenant-free" : (activeKey() === "sk_pro_demo_02" ? "tenant-pro" : "tenant-agency");
      const res = await fetch("/billing/checkout", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ tenant_id: tenantId, target_tier: tier, payment_provider: provider })
      });
      const data = await res.json();
      document.getElementById("billing-ledger").textContent = "Checkout Session Created:\n" + JSON.stringify(data, null, 2);
    }

    async function simulateUpgrade(tier) {
      clearPaywall();
      const tenantId = activeKey() === "sk_free_demo_01" ? "tenant-free" : (activeKey() === "sk_pro_demo_02" ? "tenant-pro" : "tenant-agency");
      const res = await fetch("/billing/webhook", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ tenant_id: tenantId, target_tier: tier, payment_provider: "stripe" })
      });
      await res.json();
      await refreshStatus();
    }

    refreshStatus();
  </script>
</body>
</html>
"""
