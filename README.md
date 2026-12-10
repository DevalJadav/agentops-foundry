# AgentOps Sovereign OS (`agentops-foundry` / AgentOps Cloud)

**An 8-Agent Enterprise Autonomous AI Operating System, 5-Agent Swarm Autopilot & Zero-COGS Commercial SaaS Platform (`LangGraph` + `FastMCP` + `FastAPI` + `Pydantic v2`)**

[![Python 3.12+](https://img.shields.io/badge/Python-3.12%2B-3776AB?logo=python&logoColor=white)](pyproject.toml)
[![LangGraph](https://img.shields.io/badge/Orchestration-LangGraph-1C3C3C)](src/agentops_foundry/agents/)
[![FastMCP](https://img.shields.io/badge/Protocol-FastMCP%2010%20Tools-0EA5E9)](src/agentops_foundry/mcp_hub/server.py)
[![Zero API Cost](https://img.shields.io/badge/Owner%20API%20Cost-%240.00%20(100%25%20Margin)-10B981)](src/agentops_foundry/router/gateway.py)

AgentOps Sovereign OS unifies **8 autonomous enterprise AI agents + a coordinated 5-agent Swarm Autopilot** inside a sleek, 3-column Workstation Web UI (`GET /`), a **10-tool `FastMCP` Hub**, and a multi-tenant **Stripe / LemonSqueezy SaaS Billing Engine** — all running at **$0.00 owner API cost** via local AST, OWASP/CWE, legal NLP rules, BM25, SQL schema self-healing, and optional customer BYOK (`Gemini`, `OpenAI`, `Anthropic`, `Ollama`).

---

## System Architecture

```mermaid
flowchart TB
    User["Workstation UI (9 Studios) / CLI / FastAPI Client"] --> Billing["Multi-Tenant SaaS Billing & Paywall Engine ($0 / $49 / $149 + BYOK)"]
    Billing --> Router["#8 Multi-Provider Cost & Complexity Router ($0.00 COGS)"]
    Router --> Swarm["Nexus 5-Agent Swarm Autopilot (Coordinated Release Pipeline)"]

    subgraph Agents["8 Autonomous Specialized Agents"]
        A1["#1 Code Doctor<br/>AST -> pytest -> diff"]
        A2["#2 OWASP SecOps Sentinel<br/>CWE-798/89/78/502/327 -> auto-patch -> SOC2"]
        A3["#3 SRE Incident Commander<br/>log cascade -> Matplotlib -> kubectl runbook"]
        A4["#4 Self-Healing CSV-to-BI<br/>SQLite -> OperationalError heal -> White-Label HTML5"]
        A5["#5 B2B Contract Redliner<br/>toxic clause audit -> counter-redline dossier"]
        A6["#6 FinOps Arbitrage Architect<br/>3-tier LLM cost ROI -> CFO proposal"]
        A7["#7 Citation & Compliance Guard<br/>BM25 -> adversarial critic -> grounding certificate"]
        A8["#8 Cost/Latency Gateway<br/>complexity triage + fallback chain"]
    end

    Swarm --> Agents
    Agents --> MCP["FastMCP Server Hub (10 Typed Deterministic Tools)"]
    Agents --> Trace["Hierarchical Span Waterfall & Commercial Savings Telemetry"]
```

---

## 9 Integrated Workstation Studios (`http://localhost:8000`)

1. **Nexus 5-Agent Swarm Autopilot** ([`NexusSwarmOrchestrator`](src/agentops_foundry/agents/enterprise.py)) — Runs Cost Router → OWASP SecOps Sentinel → Code Doctor AST Check → FinOps Arbitrage → Adversarial Critic sequentially with an animated SVG DAG topology and downloads a unified **Executive Swarm Mission Dossier (HTML5)**.
2. **OWASP SecOps Sentinel & Auto-Patcher** ([`SecOpsSentinelAgent`](src/agentops_foundry/agents/enterprise.py)) — Detects hardcoded secrets (`CWE-798`), SQL injection (`CWE-89`), command injection (`CWE-78`, `shell=True`, `eval`), unsafe YAML (`CWE-502`), and weak hashes (`CWE-327`), deterministically rewrites secure code, verifies AST syntax, and exports a **SOC2/OWASP Certificate**.
3. **Autonomous Python Code Doctor** ([`CodeFixAgent`](src/agentops_foundry/agents/code_fix.py)) — Inspects Python AST defects, executes isolated `pytest` verification loops (`max_iterations=3`), and emits color-coded unified diffs + PR summaries.
4. **SRE Incident Commander & Postmortem** ([`SREIncidentAgent`](src/agentops_foundry/agents/enterprise.py)) — Correlates production logs (`ConnectionPoolExhausted`, `OOMKilled`, `502 Bad Gateway`, `TimeoutError`), plots incident charts, and generates copy-paste `kubectl` / PostgreSQL remediation runbooks.
5. **White-Label CSV → BI Studio** ([`generate_csv_bi_report`](src/agentops_foundry/studio.py)) — Accepts uploaded CSV files, self-heals SQL schema aliases, plots dark-theme charts, and exports custom-branded Agency Client HTML5 reports.
6. **B2B Contract Redline Negotiator** ([`ContractRedlineAgent`](src/agentops_foundry/agents/enterprise.py)) — Flags uncapped liability, background IP assignment overreach, predatory auto-renewals, Net-90 traps, and AI data-training clauses while drafting protective counter-redlines.
7. **FinOps Cloud & LLM Arbitrage Architect** ([`FinOpsArbitrageAgent`](src/agentops_foundry/agents/enterprise.py)) — Models enterprise token spend vs. semantic cache + local routing and outputs a **CFO Arbitrage Proposal** with savings waterfall charts.
8. **Adversarial Citation & Hallucination Guard** ([`DeepResearchAgent`](src/agentops_foundry/agents/deep_research.py)) — Ranks reference corpus documents via BM25 and strips unverified/hallucinated claims (`100%` grounding).
9. **FastMCP 10-Tool Playground & SaaS Revenue Engine** ([`server.py`](src/agentops_foundry/mcp_hub/server.py), [`billing.py`](src/agentops_foundry/billing.py)) — Lets users interactively call all 10 registered `FastMCP` tools via `POST /mcp/invoke` and test Stripe / LemonSqueezy checkouts & webhooks across Free (`$0`), Pro (`$49`), and Agency (`$149`) plans.

---

## Quantitative Benchmark Results (20 Scenarios)

Generated via `agentops eval` (`evals/run_evals.py`) — **zero mocked outcomes, $0.00 external API cost across all 20 scenarios (`100.0%` pass rate)**:

| Subsystem | Passed | Total | Pass Rate | External API Cost |
| --- | ---: | ---: | ---: | ---: |
| Router & 10-Tool FastMCP Hub | 3 | 3 | 100.0% | $0.00 |
| Autonomous Code-Fix Agent | 5 | 5 | 100.0% | $0.00 |
| Deep Research & Critic Agent | 4 | 4 | 100.0% | $0.00 |
| Self-Healing Data Analyst Agent | 3 | 3 | 100.0% | $0.00 |
| OWASP SecOps Sentinel Agent | 1 | 1 | 100.0% | $0.00 |
| B2B Contract Redline Agent | 1 | 1 | 100.0% | $0.00 |
| SRE Incident Commander Agent | 1 | 1 | 100.0% | $0.00 |
| FinOps Arbitrage Architect | 1 | 1 | 100.0% | $0.00 |
| Nexus 5-Agent Swarm Autopilot | 1 | 1 | 100.0% | $0.00 |
| **Total** | **20** | **20** | **100.0%** | **$0.00** |

---

## Quickstart

```bash
# Run directly with Docker from GitHub (zero manual clone needed):
docker build -t agentops-cloud:latest https://github.com/DevalJadav/agentops-foundry.git
docker run -d --name agentops-cloud -p 8000:8000 agentops-cloud:latest

# Or locally in Python 3.12+:
pip install -e .
pytest -v
agentops eval
uvicorn agentops_foundry.api:app --reload --port 8000
```
