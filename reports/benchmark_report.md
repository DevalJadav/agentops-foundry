# AgentOps Foundry — Quantitative Benchmark Report

- **Total Scenarios:** 20
- **Pass Rate:** 20/20 (100.0%)
- **Average Execution Latency:** 1268.77 ms
- **Total External API Cost:** `$0.00` (Zero-Key Local Mode)

## Subsystem Summary

| Subsystem | Passed | Total | Pass Rate | Avg Latency (ms) | Cost (USD) |
| --- | ---: | ---: | ---: | ---: | ---: |
| Router & MCP Hub | 3 | 3 | 100.0% | 4.89 | $0.00 |
| Code-Fix Agent | 5 | 5 | 100.0% | 4765.24 | $0.00 |
| Deep Research Agent | 4 | 4 | 100.0% | 71.53 | $0.00 |
| Data Analyst Agent | 3 | 3 | 100.0% | 187.35 | $0.00 |
| SecOps Sentinel | 1 | 1 | 100.0% | 2.85 | $0.00 |
| Contract Redliner | 1 | 1 | 100.0% | 1.27 | $0.00 |
| SRE Commander | 1 | 1 | 100.0% | 171.83 | $0.00 |
| FinOps Arbitrage | 1 | 1 | 100.0% | 223.9 | $0.00 |
| Swarm Autopilot | 1 | 1 | 100.0% | 286.42 | $0.00 |

## Case-Level Results

| ID | Subsystem | Scenario | Status | Latency (ms) | Details |
| --- | --- | --- | --- | ---: | --- |
| RTR-01 | Router & MCP Hub | Low-complexity prompt routes to local-free-fast at $0.00 | PASS | 0.3 | provider=local-free-fast, complexity=LOW |
| RTR-02 | Router & MCP Hub | Primary failure triggers automatic zero-cost fallback chain | PASS | 0.06 | fallback=True, selected=local-free-fast |
| MCP-01 | Router & MCP Hub | FastMCP hub registers 10 tools and AST detector flags bugs | PASS | 14.3 | tools=10, bugs=3 |
| FIX-01 | Code-Fix Agent | Autonomous AST+pytest repair on `discount_calculator` | PASS | 5581.45 | passed=True, iterations=2 |
| FIX-02 | Code-Fix Agent | Autonomous AST+pytest repair on `token_bucket` | PASS | 5511.84 | passed=True, iterations=2 |
| FIX-03 | Code-Fix Agent | Autonomous AST+pytest repair on `json_sanitizer` | PASS | 3553.18 | passed=True, iterations=1 |
| FIX-04 | Code-Fix Agent | Autonomous AST+pytest repair on `retry_backoff` | PASS | 3572.78 | passed=True, iterations=1 |
| FIX-05 | Code-Fix Agent | Autonomous AST+pytest repair on `metric_aggregator` | PASS | 5606.97 | passed=True, iterations=2 |
| RES-01 | Deep Research Agent | Research + critic (without hallucination injection) | PASS | 72.41 | grounding=1.00, revisions=1, rejected_pruned=0 |
| RES-02 | Deep Research Agent | Research + critic (with hallucination injection) | PASS | 71.25 | grounding=1.00, revisions=2, rejected_pruned=1 |
| RES-03 | Deep Research Agent | Research + critic (without hallucination injection) | PASS | 70.86 | grounding=1.00, revisions=1, rejected_pruned=0 |
| RES-04 | Deep Research Agent | Research + critic (with hallucination injection) | PASS | 71.59 | grounding=1.00, revisions=2, rejected_pruned=1 |
| DAT-01 | Data Analyst Agent | SQL traceback self-healing & chart: Compare average agent latency and total toke | PASS | 211.81 | attempts=3, healed=True, rows=4 |
| DAT-02 | Data Analyst Agent | SQL traceback self-healing & chart: Show deployment uptime and error rate across | PASS | 183.64 | attempts=2, healed=True, rows=5 |
| DAT-03 | Data Analyst Agent | SQL traceback self-healing & chart: Analyze incident count and average MTTR minu | PASS | 166.6 | attempts=2, healed=True, rows=3 |
| SEC-01 | SecOps Sentinel | OWASP CWE scan detects & auto-patches secrets/SQLi/CMDi | PASS | 2.85 | score=22->100, fixed=3 |
| LEG-01 | Contract Redliner | B2B contract review flags predatory clauses & drafts counter-redlines | PASS | 1.27 | risk=72 (CRITICAL), redlines=3 |
| SRE-01 | SRE Commander | Correlates incident logs into root cause chart & kubectl/SQL runbooks | PASS | 171.83 | root_cause=Database connection pool saturation, cmds=3 |
| FIN-01 | FinOps Arbitrage | Simulates 3-tier zero-COGS LLM arbitrage & generates CFO proposal | PASS | 223.9 | annual_savings=$46,368.00, reduction=92.0% |
| SWM-01 | Swarm Autopilot | Coordinates 5-agent DAG mission & emits verified HTML5 dossier | PASS | 286.42 | stages=5, sec=100, grd=1.0 |
