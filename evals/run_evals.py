"""15-case quantitative evaluation suite across all 4 AgentOps Foundry subsystems."""

from __future__ import annotations

import json
import tempfile
import time
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

from agentops_foundry.agents.code_fix import CodeFixAgent
from agentops_foundry.agents.data_analyst import DataAnalystAgent, create_sample_analytics_db
from agentops_foundry.agents.deep_research import DeepResearchAgent
from agentops_foundry.agents.enterprise import (
    ContractRedlineAgent,
    FinOpsArbitrageAgent,
    NexusSwarmOrchestrator,
    SecOpsSentinelAgent,
    SREIncidentAgent,
)
from agentops_foundry.mcp_hub.server import (
    get_registered_tools_metadata,
    inspect_python_ast,
)
from agentops_foundry.models import (
    AgentDomain,
    CodeFixRequest,
    ContractRedlineRequest,
    DataAnalysisRequest,
    FinOpsArbitrageRequest,
    ResearchRequest,
    SecOpsScanRequest,
    SREIncidentRequest,
    SwarmAutopilotRequest,
    TaskComplexity,
)
from agentops_foundry.router.gateway import MultiProviderRouter


@dataclass
class EvalCaseResult:
    case_id: str
    subsystem: str
    description: str
    passed: bool
    latency_ms: float
    cost_usd: float
    details: str


def run_benchmark_suite(output_dir: str | Path | None = None) -> dict[str, Any]:
    """Execute all 20 deterministic benchmark scenarios and persist JSON + Markdown reports."""
    reports_dir = Path(output_dir) if output_dir else Path.cwd() / "reports"
    reports_dir.mkdir(parents=True, exist_ok=True)

    router = MultiProviderRouter()
    code_agent = CodeFixAgent(router)
    research_agent = DeepResearchAgent(router)
    data_agent = DataAnalystAgent(router)
    secops_agent = SecOpsSentinelAgent(router)
    contract_agent = ContractRedlineAgent(router)
    sre_agent = SREIncidentAgent(router)
    finops_agent = FinOpsArbitrageAgent(router)
    swarm_orchestrator = NexusSwarmOrchestrator(router)

    results: list[EvalCaseResult] = []

    # --- Subsystem 4: Router & FastMCP Hub (3 cases) ---
    t0 = time.perf_counter()
    d1 = router.route("Summarize MCP architecture")
    ok1 = (
        d1.domain == AgentDomain.DEEP_RESEARCH
        and d1.complexity == TaskComplexity.LOW
        and d1.selected_provider == "local-free-fast"
        and d1.cost_usd == 0.0
    )
    results.append(
        EvalCaseResult(
            case_id="RTR-01",
            subsystem="Router & MCP Hub",
            description="Low-complexity prompt routes to local-free-fast at $0.00",
            passed=ok1,
            latency_ms=round((time.perf_counter() - t0) * 1000, 2),
            cost_usd=0.0,
            details=f"provider={d1.selected_provider}, complexity={d1.complexity.value}",
        )
    )

    t0 = time.perf_counter()
    d2 = router.route(
        "Perform multi-agent self-healing root-cause patch and verify pytest benchmark",
        simulate_primary_failure=True,
    )
    ok2 = d2.fallback_triggered and d2.selected_provider == "local-free-fast" and d2.cost_usd == 0.0
    results.append(
        EvalCaseResult(
            case_id="RTR-02",
            subsystem="Router & MCP Hub",
            description="Primary failure triggers automatic zero-cost fallback chain",
            passed=ok2,
            latency_ms=round((time.perf_counter() - t0) * 1000, 2),
            cost_usd=0.0,
            details=f"fallback={d2.fallback_triggered}, selected={d2.selected_provider}",
        )
    )

    t0 = time.perf_counter()
    tools = get_registered_tools_metadata()
    ast_res = inspect_python_ast("def bad(x, items=[]):\n    return x / len(items)\n")
    ok3 = len(tools) == 10 and len(ast_res["potential_bugs"]) >= 2
    results.append(
        EvalCaseResult(
            case_id="MCP-01",
            subsystem="Router & MCP Hub",
            description="FastMCP hub registers 10 tools and AST detector flags bugs",
            passed=ok3,
            latency_ms=round((time.perf_counter() - t0) * 1000, 2),
            cost_usd=0.0,
            details=f"tools={len(tools)}, bugs={len(ast_res['potential_bugs'])}",
        )
    )

    # --- Subsystem 1: Autonomous Code-Fix Agent (5 cases) ---
    scenarios = [
        ("FIX-01", "discount_calculator"),
        ("FIX-02", "token_bucket"),
        ("FIX-03", "json_sanitizer"),
        ("FIX-04", "retry_backoff"),
        ("FIX-05", "metric_aggregator"),
    ]
    for case_id, scenario in scenarios:
        res = code_agent.run(CodeFixRequest(scenario_id=scenario, max_iterations=3))
        ok = res.passed and res.iterations_taken >= 1 and bool(res.patch_diff.strip())
        results.append(
            EvalCaseResult(
                case_id=case_id,
                subsystem="Code-Fix Agent",
                description=f"Autonomous AST+pytest repair on `{scenario}`",
                passed=ok,
                latency_ms=round(res.trace.total_duration_ms, 2),
                cost_usd=res.routing.cost_usd,
                details=f"passed={res.passed}, iterations={res.iterations_taken}",
            )
        )

    # --- Subsystem 2: Deep Research & Critic Agent (4 cases) ---
    with tempfile.TemporaryDirectory(prefix="agentops_eval_res_") as tmp_dir:
        r_cases = [
            ("RES-01", "Stateful LangGraph cycles and self-healing verification", False, 1.0),
            ("RES-02", "Adversarial citation critic grounding loop", True, 1.0),
            ("RES-03", "Model Context Protocol FastMCP tool architecture", False, 1.0),
            ("RES-04", "Multi-provider zero-cost LLM routing and observability", True, 1.0),
        ]
        for case_id, query, inject_hallucination, min_score in r_cases:
            case_dir = Path(tmp_dir) / case_id
            res = research_agent.run(
                ResearchRequest(
                    query=query,
                    top_k=4,
                    max_revisions=2,
                    inject_ungrounded_claim=inject_hallucination,
                    export_dir=str(case_dir),
                )
            )
            critic_caught = (
                res.rejected_claims_count >= 1 and res.revisions_taken == 2
                if inject_hallucination
                else res.rejected_claims_count == 0
            )
            ok = (
                res.grounding_score >= min_score
                and critic_caught
                and res.exported_md_path is not None
                and Path(res.exported_md_path).exists()
            )
            results.append(
                EvalCaseResult(
                    case_id=case_id,
                    subsystem="Deep Research Agent",
                    description=f"Research + critic ({'with' if inject_hallucination else 'without'} hallucination injection)",
                    passed=ok,
                    latency_ms=round(res.trace.total_duration_ms, 2),
                    cost_usd=res.routing.cost_usd,
                    details=(
                        f"grounding={res.grounding_score:.2f}, revisions={res.revisions_taken}, "
                        f"rejected_pruned={res.rejected_claims_count}"
                    ),
                )
            )

    # --- Subsystem 3: Self-Healing Data Analyst Agent (3 cases) ---
    with tempfile.TemporaryDirectory(prefix="agentops_eval_sql_") as tmp_dir:
        db_path = create_sample_analytics_db(Path(tmp_dir) / "eval_telemetry.db")
        sql_questions = [
            ("DAT-01", "Compare average agent latency and total tokens by team"),
            ("DAT-02", "Show deployment uptime and error rate across services"),
            ("DAT-03", "Analyze incident count and average MTTR minutes by severity"),
        ]
        for case_id, question in sql_questions:
            chart_out = Path(tmp_dir) / f"{case_id}.png"
            res = data_agent.run(
                DataAnalysisRequest(
                    question=question,
                    db_path=str(db_path),
                    max_retries=3,
                    simulate_initial_schema_error=True,
                    chart_output_path=str(chart_out),
                )
            )
            ok = (
                res.healed_from_error
                and res.attempts_taken >= 2
                and len(res.result_rows) > 0
                and chart_out.exists()
            )
            results.append(
                EvalCaseResult(
                    case_id=case_id,
                    subsystem="Data Analyst Agent",
                    description=f"SQL traceback self-healing & chart: {question[:44]}",
                    passed=ok,
                    latency_ms=round(res.trace.total_duration_ms, 2),
                    cost_usd=res.routing.cost_usd,
                    details=f"attempts={res.attempts_taken}, healed={res.healed_from_error}, rows={len(res.result_rows)}",
                )
            )

    # --- Subsystems 5–8 + Swarm Autopilot (5 cases) ---
    with tempfile.TemporaryDirectory(prefix="agentops_eval_ent_") as ent_dir:
        ent_path = Path(ent_dir)

        sec_res = secops_agent.run(
            SecOpsScanRequest(
                source_code=(
                    'import subprocess\n'
                    'SECRET_KEY = "sk-live-secret-99887766"\n'
                    'def run(cur, uid, arg):\n'
                    '    cur.execute(f"SELECT * FROM u WHERE id={uid}")\n'
                    '    subprocess.run(arg, shell=True)\n'
                ),
            ),
            reports_dir=ent_path,
        )
        results.append(
            EvalCaseResult(
                case_id="SEC-01",
                subsystem="SecOps Sentinel",
                description="OWASP CWE scan detects & auto-patches secrets/SQLi/CMDi",
                passed=(
                    sec_res.vulnerability_count >= 3
                    and sec_res.security_score_after == 100
                    and sec_res.syntax_verified
                ),
                latency_ms=round(sec_res.trace.total_duration_ms, 2),
                cost_usd=sec_res.routing.cost_usd,
                details=f"score={sec_res.security_score_before}->{sec_res.security_score_after}, fixed={sec_res.vulnerability_count}",
            )
        )

        leg_res = contract_agent.run(
            ContractRedlineRequest(
                contract_text=(
                    "Vendor agrees to unlimited liability. Provider assigns all pre-existing intellectual property. "
                    "Agreement shall automatically renew for successive 3-year terms unless 90 days prior written notice."
                )
            ),
            reports_dir=ent_path,
        )
        results.append(
            EvalCaseResult(
                case_id="LEG-01",
                subsystem="Contract Redliner",
                description="B2B contract review flags predatory clauses & drafts counter-redlines",
                passed=leg_res.flagged_count >= 3 and leg_res.overall_risk_score >= 60,
                latency_ms=round(leg_res.trace.total_duration_ms, 2),
                cost_usd=leg_res.routing.cost_usd,
                details=f"risk={leg_res.overall_risk_score} ({leg_res.risk_level}), redlines={leg_res.flagged_count}",
            )
        )

        sre_res = sre_agent.run(
            SREIncidentRequest(
                log_text=(
                    "ERROR ConnectionPoolExhausted latency 2200ms\n"
                    "CRITICAL OOMKilled pod/api-gateway\n"
                    "ERROR 502 Bad Gateway timeout 3100ms\n"
                )
            ),
            reports_dir=ent_path,
        )
        results.append(
            EvalCaseResult(
                case_id="SRE-01",
                subsystem="SRE Commander",
                description="Correlates incident logs into root cause chart & kubectl/SQL runbooks",
                passed=(
                    len(sre_res.remediation_commands) >= 2
                    and sre_res.chart_base64.startswith("data:image/png;base64,")
                ),
                latency_ms=round(sre_res.trace.total_duration_ms, 2),
                cost_usd=sre_res.routing.cost_usd,
                details=f"root_cause={sre_res.root_cause[:36]}, cmds={len(sre_res.remediation_commands)}",
            )
        )

        fin_res = finops_agent.run(
            FinOpsArbitrageRequest(monthly_requests=400000, current_model="gpt-4o"),
            reports_dir=ent_path,
        )
        results.append(
            EvalCaseResult(
                case_id="FIN-01",
                subsystem="FinOps Arbitrage",
                description="Simulates 3-tier zero-COGS LLM arbitrage & generates CFO proposal",
                passed=fin_res.annual_savings_usd > 10000 and fin_res.savings_pct >= 80.0,
                latency_ms=round(fin_res.trace.total_duration_ms, 2),
                cost_usd=fin_res.routing.cost_usd,
                details=f"annual_savings=${fin_res.annual_savings_usd:,.2f}, reduction={fin_res.savings_pct}%",
            )
        )

        swm_res = swarm_orchestrator.run(
            SwarmAutopilotRequest(
                mission_objective="Launch readiness verification across security, AST, FinOps, and citation grounding.",
            ),
            reports_dir=ent_path,
        )
        results.append(
            EvalCaseResult(
                case_id="SWM-01",
                subsystem="Swarm Autopilot",
                description="Coordinates 5-agent DAG mission & emits verified HTML5 dossier",
                passed=(
                    len(swm_res.stages) == 5
                    and swm_res.syntax_verified
                    and swm_res.security_score_after == 100
                    and swm_res.grounding_score == 1.0
                ),
                latency_ms=round(swm_res.trace.total_duration_ms, 2),
                cost_usd=swm_res.routing.cost_usd,
                details=f"stages={len(swm_res.stages)}, sec={swm_res.security_score_after}, grd={swm_res.grounding_score}",
            )
        )

    total_cases = len(results)
    passed_cases = sum(1 for r in results if r.passed)
    pass_rate = round((passed_cases / max(1, total_cases)) * 100.0, 2)
    avg_latency = round(sum(r.latency_ms for r in results) / max(1, total_cases), 2)
    total_cost = round(sum(r.cost_usd for r in results), 4)

    by_subsystem: dict[str, dict[str, Any]] = {}
    for item in results:
        bucket = by_subsystem.setdefault(
            item.subsystem,
            {"total": 0, "passed": 0, "latencies": []},
        )
        bucket["total"] += 1
        bucket["passed"] += 1 if item.passed else 0
        bucket["latencies"].append(item.latency_ms)

    subsystem_summary = {
        name: {
            "passed": b["passed"],
            "total": b["total"],
            "pass_rate_pct": round((b["passed"] / b["total"]) * 100.0, 1),
            "avg_latency_ms": round(sum(b["latencies"]) / len(b["latencies"]), 2),
        }
        for name, b in by_subsystem.items()
    }

    payload = {
        "total_cases": total_cases,
        "passed_cases": passed_cases,
        "pass_rate_pct": pass_rate,
        "avg_latency_ms": avg_latency,
        "total_cost_usd": total_cost,
        "subsystem_summary": subsystem_summary,
        "cases": [asdict(r) for r in results],
    }

    json_path = reports_dir / "eval_results.json"
    json_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")

    md_lines = [
        "# AgentOps Foundry — Quantitative Benchmark Report",
        "",
        f"- **Total Scenarios:** {total_cases}",
        f"- **Pass Rate:** {passed_cases}/{total_cases} ({pass_rate}%)",
        f"- **Average Execution Latency:** {avg_latency} ms",
        f"- **Total External API Cost:** `${total_cost:.2f}` (Zero-Key Local Mode)",
        "",
        "## Subsystem Summary",
        "",
        "| Subsystem | Passed | Total | Pass Rate | Avg Latency (ms) | Cost (USD) |",
        "| --- | ---: | ---: | ---: | ---: | ---: |",
    ]
    for name, s in subsystem_summary.items():
        md_lines.append(
            f"| {name} | {s['passed']} | {s['total']} | {s['pass_rate_pct']}% | {s['avg_latency_ms']} | $0.00 |"
        )

    md_lines.extend(
        [
            "",
            "## Case-Level Results",
            "",
            "| ID | Subsystem | Scenario | Status | Latency (ms) | Details |",
            "| --- | --- | --- | --- | ---: | --- |",
        ]
    )
    for r in results:
        status = "PASS" if r.passed else "FAIL"
        md_lines.append(
            f"| {r.case_id} | {r.subsystem} | {r.description} | {status} | {r.latency_ms} | {r.details} |"
        )

    md_path = reports_dir / "benchmark_report.md"
    md_path.write_text("\n".join(md_lines) + "\n", encoding="utf-8")

    payload["json_path"] = str(json_path)
    payload["markdown_path"] = str(md_path)
    return payload


if __name__ == "__main__":
    summary = run_benchmark_suite()
    print(
        f"Completed {summary['passed_cases']}/{summary['total_cases']} evals "
        f"({summary['pass_rate_pct']}%) | avg={summary['avg_latency_ms']}ms | cost=${summary['total_cost_usd']:.2f}"
    )
