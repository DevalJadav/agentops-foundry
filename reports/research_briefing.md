# Deep Research Briefing: LangGraph cyclic agents, FastMCP tool hubs, and citation grounding

## 1. Planned Sub-Queries
- LangGraph cyclic agents, FastMCP tool hubs, and citation grounding architecture orchestration langgraph
- LangGraph cyclic agents, FastMCP tool hubs, and citation grounding verification critic grounding observability
- LangGraph cyclic agents, FastMCP tool hubs, and citation grounding mcp tools routing sql code repair

## 2. Verified Synthesis
- Adversarial critic verification inspects every sentence in a synthesized report against retrieved source documents and explicit document citation tags [DOC-04].
- Stateful cyclic graphs model multi-step agent reasoning with explicit typed state, conditional routing edges, and deterministic retry bounds such as max_iterations=3 [DOC-01].
- The Model Context Protocol decouples agent orchestration from execution sandboxes by exposing typed tools over stdio or HTTP via FastMCP [DOC-02].
- # AgentOps Foundry — Quantitative Benchmark Report

- **Total Scenarios:** 15
- **Pass Rate:** 15/15 (100.0%)
- **Average Execution Latency:** 2006.06 ms
- **Total External API Cost:** `$0.00` (Zero-Key Local Mode)

## Subsystem Summary

| Subsystem | Passed | Total | Pass Rate | Avg Latency (ms) | Cost (USD) |
| --- | ---: | ---: | ---: | ---: | ---: |
| Router & MCP Hub | 3 | 3 | 100.0% | 5.74 | $0.00 |
| Code-Fix Agent | 5 | 5 | 100.0% | 5838.2 | $0.00 |
| Deep Research Agent | 4 | 4 | 100.0% | 71.1 | $0.00 |
| Data Analyst Agent | 3 | 3 | 100.0% | 199.4 | $0.00 |

## Case-Level Results

| ID | Subsystem | Scenario | Status | Latency (ms) | Details |
| --- | --- | --- | --- | ---: | --- |
| RTR-01 | Router & MCP Hub | Low-complexity prompt routes to local-free-fast at $0.00 | PASS | 0.28 | provider=local-free-fast, complexity=LOW |
| RTR-02 | Router & MCP Hub | Primary failure triggers automatic zero-cost fallback chain | PASS | 0.05 | fallback=True, selected=local-free-fast |
| MCP-01 | Router & MCP Hub | FastMCP hub registers 6 tools and AST detector flags bugs | PASS | 16.89 | tools=6, bugs=3 |
| FIX-01 | Code-Fix Agent | Autonomous AST+pytest repair on `discount_calculator` | PASS | 6741.89 | passed=True, iterations=2 |
| FIX-02 | Code-Fix Agent | Autonomous AST+pytest repair on `token_bucket` | PASS | 6685.68 | passed=True, iterations=2 |
| FIX-03 | Code-Fix Agent | Autonomous AST+pytest repair on `json_sanitizer` | PASS | 4414.98 | passed=True, iterations=1 |
| FIX-04 | Code-Fix Agent | Autonomous AST+pytest repair on `retry_backoff` | PASS | 4571.55 | passed=True, iterations=1 |
| FIX-05 | Code-Fix Agent | Autonomous AST+pytest repair on `metric_aggregator` | PASS | 6776.91 | passed=True, iterations=2 |
| RES-01 | Deep Research Agent | Research + critic (without hallucination injection) | PASS | 72.41 | grounding=1.00, revisions=1, rejected_pruned=0 |
| RES-02 | Deep Research Agent | Research + critic (with hallucination injection) | PASS | 71.45 | groundi [LOCAL-01].

## 3. Adversarial Critic Audit
- **Revisions Taken:** 2
- **Rejected Claims Pruned:** 1
- **Final Grounding Score:** 100.00%

## 4. Source Bibliography
- **[DOC-04] Adversarial Critic Loops for Citation Grounding** (`internal://docs/citation-grounding`, score=10.3416)
- **[DOC-01] Stateful Cyclic Agent Graphs with LangGraph** (`internal://docs/langgraph-cycles`, score=9.0291)
- **[DOC-02] Model Context Protocol (MCP) & Tool Standardization** (`internal://docs/mcp-architecture`, score=8.0159)
- **[LOCAL-01] Benchmark Report** (`file:///home/antigravity/agentops-foundry/reports/benchmark_report.md`, score=7.2812)
