# AgentOps Foundry — Quantitative Benchmark Report

- **Total Scenarios:** 15
- **Pass Rate:** 15/15 (100.0%)
- **Average Execution Latency:** 1761.06 ms
- **Total External API Cost:** `$0.00` (Zero-Key Local Mode)

## Subsystem Summary

| Subsystem | Passed | Total | Pass Rate | Avg Latency (ms) | Cost (USD) |
| --- | ---: | ---: | ---: | ---: | ---: |
| Router & MCP Hub | 3 | 3 | 100.0% | 6.08 | $0.00 |
| Code-Fix Agent | 5 | 5 | 100.0% | 5080.39 | $0.00 |
| Deep Research Agent | 4 | 4 | 100.0% | 70.37 | $0.00 |
| Data Analyst Agent | 3 | 3 | 100.0% | 238.09 | $0.00 |

## Case-Level Results

| ID | Subsystem | Scenario | Status | Latency (ms) | Details |
| --- | --- | --- | --- | ---: | --- |
| RTR-01 | Router & MCP Hub | Low-complexity prompt routes to local-free-fast at $0.00 | PASS | 0.29 | provider=local-free-fast, complexity=LOW |
| RTR-02 | Router & MCP Hub | Primary failure triggers automatic zero-cost fallback chain | PASS | 0.05 | fallback=True, selected=local-free-fast |
| MCP-01 | Router & MCP Hub | FastMCP hub registers 6 tools and AST detector flags bugs | PASS | 17.89 | tools=6, bugs=3 |
| FIX-01 | Code-Fix Agent | Autonomous AST+pytest repair on `discount_calculator` | PASS | 7364.61 | passed=True, iterations=2 |
| FIX-02 | Code-Fix Agent | Autonomous AST+pytest repair on `token_bucket` | PASS | 5313.32 | passed=True, iterations=2 |
| FIX-03 | Code-Fix Agent | Autonomous AST+pytest repair on `json_sanitizer` | PASS | 3565.09 | passed=True, iterations=1 |
| FIX-04 | Code-Fix Agent | Autonomous AST+pytest repair on `retry_backoff` | PASS | 3652.36 | passed=True, iterations=1 |
| FIX-05 | Code-Fix Agent | Autonomous AST+pytest repair on `metric_aggregator` | PASS | 5506.55 | passed=True, iterations=2 |
| RES-01 | Deep Research Agent | Research + critic (without hallucination injection) | PASS | 70.64 | grounding=1.00, revisions=1, rejected_pruned=0 |
| RES-02 | Deep Research Agent | Research + critic (with hallucination injection) | PASS | 70.41 | grounding=1.00, revisions=2, rejected_pruned=1 |
| RES-03 | Deep Research Agent | Research + critic (without hallucination injection) | PASS | 69.86 | grounding=1.00, revisions=1, rejected_pruned=0 |
| RES-04 | Deep Research Agent | Research + critic (with hallucination injection) | PASS | 70.56 | grounding=1.00, revisions=2, rejected_pruned=1 |
| DAT-01 | Data Analyst Agent | SQL traceback self-healing & chart: Compare average agent latency and total toke | PASS | 280.49 | attempts=3, healed=True, rows=4 |
| DAT-02 | Data Analyst Agent | SQL traceback self-healing & chart: Show deployment uptime and error rate across | PASS | 217.97 | attempts=2, healed=True, rows=5 |
| DAT-03 | Data Analyst Agent | SQL traceback self-healing & chart: Analyze incident count and average MTTR minu | PASS | 215.82 | attempts=2, healed=True, rows=3 |
