# AgentOps Foundry

**A Zero-Key, Production-Grade Multi-Agent AI Engineering Monorepo (`LangGraph` + `FastMCP` + `FastAPI` + `Pydantic v2`)**

[![Python 3.12+](https://img.shields.io/badge/Python-3.12%2B-3776AB?logo=python&logoColor=white)](pyproject.toml)
[![LangGraph](https://img.shields.io/badge/Orchestration-LangGraph-1C3C3C)](src/agentops_foundry/agents/)
[![FastMCP](https://img.shields.io/badge/Protocol-FastMCP-0EA5E9)](src/agentops_foundry/mcp_hub/server.py)
[![Zero API Cost](https://img.shields.io/badge/API%20Keys-Not%20Required%20(%240.00)-10B981)](src/agentops_foundry/router/gateway.py)

AgentOps Foundry unifies **4 flagship production AI agent architectures** into one modular, strictly typed Python platform that runs **100% locally with zero paid API keys** (using built-in AST, BM25, SQL schema-healing, and rule-guided execution engines, with optional plug-in support for local Ollama).

---

## System Architecture

```mermaid
flowchart TB
    User["User / CLI / FastAPI Client"] --> Router["#4 Multi-Provider Cost & Complexity Router"]
    Router -->|"LOW -> local-free-fast / HIGH -> local-free-reasoning"| Agents

    subgraph Agents["LangGraph Stateful Cyclic Agents"]
        A1["#1 Autonomous CI Code-Fix Agent<br/>diagnose -> patch -> pytest verify -> PR diff"]
        A2["#2 Deep Research & Critic Pipeline<br/>plan -> BM25 retrieve -> synthesize -> critic gate -> pandoc"]
        A3["#3 Self-Healing Data Analyst<br/>schema -> SQL -> catch OperationalError -> heal -> matplotlib"]
    end

    Agents --> MCP["#4 Custom FastMCP Server Hub (6 Typed Tools)"]
    MCP --> T1["inspect_python_ast / run_pytest_in_sandbox"]
    MCP --> T2["search_research_corpus / verify_claim_grounding"]
    MCP --> T3["inspect_sqlite_schema / execute_sqlite_query"]
    Agents --> Trace["Structured Span Tracer ($0.00 cost & ms latency)"]
```

### Agent State Graphs

```mermaid
stateDiagram-v2
    state "CodeFixAgent (#1)" as CodeFix {
        [*] --> diagnose
        diagnose --> patch: pytest failed
        diagnose --> pr_summary: pytest passed
        patch --> verify
        verify --> patch: failed & iter < max
        verify --> pr_summary: passed or max reached
        pr_summary --> [*]
    }

    state "DeepResearchAgent (#2)" as Research {
        [*] --> planner
        planner --> retriever
        retriever --> synthesizer
        synthesizer --> critic
        critic --> synthesizer: ungrounded claims & rev < max
        critic --> exporter: grounding == 1.0
        exporter --> [*]
    }

    state "DataAnalystAgent (#3)" as DataAnalyst {
        [*] --> schema
        schema --> sql_gen
        sql_gen --> execute_sql
        execute_sql --> heal_sql: OperationalError & retries left
        heal_sql --> execute_sql
        execute_sql --> visualize: query succeeded
        visualize --> [*]
    }
```

---

## Key Engineering Highlights

1. **Multi-Provider Complexity Router & FastMCP Server Hub (`router/gateway.py`, `mcp_hub/server.py`)**
   - Classifies prompts by domain (`CODE_FIX`, `DEEP_RESEARCH`, `DATA_ANALYST`) and complexity (`LOW`, `MEDIUM`, `HIGH`).
   - Supports zero-cost tiers (`local-free-fast`, `local-free-reasoning`, optional `ollama-local`) with automatic fallback chains and commercial API cost-savings attribution.
   - Exposes 6 deterministic tools over `FastMCP`: `inspect_python_ast`, `run_pytest_in_sandbox`, `search_research_corpus`, `verify_claim_grounding`, `inspect_sqlite_schema`, and `execute_sqlite_query`.

2. **Autonomous CI / Code-Fix & PR Review Agent (`agents/code_fix.py`)**
   - Diagnoses buggy Python modules via AST static analysis + real isolated `pytest` subprocess execution.
   - Generates targeted patches, verifies fixes in a bounded self-healing loop (`max_iterations=3`), and emits a unified diff + GitHub-ready PR review markdown summary.

3. **Multi-Agent Deep Research & Adversarial Citation Critic (`agents/deep_research.py`)**
   - Decomposes research questions into sub-queries, ranks documents using BM25/TF-IDF retrieval, synthesizes cited reports (`[DOC-XX]`), and gates publication through an **adversarial critic** that detects and prunes ungrounded claims before exporting Markdown and Pandoc HTML5 briefings.

4. **Self-Healing Data Analyst & SQL/Pandas Sandbox Agent (`agents/data_analyst.py`)**
   - Introspects SQLite table schemas (`PRAGMA table_info`), catches real `sqlite3.OperationalError` tracebacks on schema/column mismatches, automatically repairs invalid column aliases using schema mapping + fuzzy matching, summarizes results with `pandas`, and plots dark-themed charts via `matplotlib`.

---

## Quantitative Benchmark Results (15 Scenarios)

Generated via `agentops eval` (`evals/run_evals.py`) — **zero mocked test outcomes, zero paid API keys**:

| Subsystem | Passed | Total | Pass Rate | Avg Latency (ms) | External API Cost |
| --- | ---: | ---: | ---: | ---: | ---: |
| Router & MCP Hub | 3 | 3 | 100.0% | 5.74 ms | $0.00 |
| Code-Fix Agent | 5 | 5 | 100.0% | 5838.20 ms | $0.00 |
| Deep Research Agent | 4 | 4 | 100.0% | 71.10 ms | $0.00 |
| Data Analyst Agent | 3 | 3 | 100.0% | 199.40 ms | $0.00 |
| **Total** | **15** | **15** | **100.0%** | **2006.06 ms** | **$0.00** |

*(Run `agentops eval` to regenerate machine timings in [`reports/benchmark_report.md`](reports/benchmark_report.md) and [`reports/eval_results.json`](reports/eval_results.json).)*

---

## Quickstart

```bash
# 1. Install in editable mode
uv pip install -e .

# 2. Run the full unit & integration test suite
pytest -v

# 3. Run the 15-case benchmark suite
agentops eval

# 4. Run the end-to-end Rich CLI demo (generates reports + chart PNG)
agentops demo

# 5. Start the FastAPI server
uvicorn agentops_foundry.api:app --reload --port 8000
```

---

## CV / Resume Bullet Points (Copy-Paste Ready)

- **AI Systems / Agent Engineer:** Architected **AgentOps Foundry**, a multi-agent orchestration platform unifying `LangGraph` stateful cyclic workflows, a `FastMCP` 6-tool execution hub, and a complexity-aware LLM router with automated fallback chains and span-level latency/cost telemetry (`100%` pass rate across `15` deterministic evaluation scenarios).
- **Software / DevTools Engineer:** Built an autonomous CI code-repair agent combining Python AST static analysis and isolated `pytest` sandbox loops to diagnose defects, apply bounded iterative patches (`max_iterations=3`), and generate verified unified diffs and PR summaries across `5` failure classes.
- **Applied AI / Data Engineer:** Engineered a self-healing Text-to-SQL and Pandas/Matplotlib analytics agent that introspects SQLite schemas (`PRAGMA table_info`), catches `OperationalError` tracebacks, repairs hallucinated column aliases automatically, and produces statistical memos and charts; paired with an adversarial citation-critic research pipeline achieving `100%` claim grounding before `Pandoc` HTML export.
