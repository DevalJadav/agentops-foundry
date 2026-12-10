"""Tests for MultiProviderRouter and FastMCP hub tools."""

from __future__ import annotations

from agentops_foundry.agents.data_analyst import create_sample_analytics_db
from agentops_foundry.mcp_hub.server import (
    analyze_contract_clauses,
    correlate_sre_incident_logs,
    execute_sqlite_query,
    get_registered_tools_metadata,
    inspect_python_ast,
    inspect_sqlite_schema,
    invoke_registered_tool,
    scan_code_security_owasp,
    search_research_corpus,
    simulate_finops_arbitrage,
    verify_claim_grounding,
)
from agentops_foundry.models import AgentDomain, TaskComplexity
from agentops_foundry.router.gateway import MultiProviderRouter


def test_router_domain_and_complexity_routing() -> None:
    router = MultiProviderRouter()

    low = router.route("Summarize MCP tools")
    assert low.domain == AgentDomain.DEEP_RESEARCH
    assert low.complexity == TaskComplexity.LOW
    assert low.selected_provider == "local-free-fast"
    assert low.cost_usd == 0.0
    assert low.cost_saved_usd > 0.0

    high_code = router.route(
        "Perform multi-agent self-healing root-cause patch and verify pytest benchmark"
    )
    assert high_code.domain == AgentDomain.CODE_FIX
    assert high_code.complexity == TaskComplexity.HIGH
    assert high_code.selected_provider == "local-free-reasoning"
    assert high_code.cost_usd == 0.0


def test_router_automatic_fallback_on_simulated_failure() -> None:
    router = MultiProviderRouter()
    decision = router.route(
        "Analyze SQLite query traceback and render chart",
        simulate_primary_failure=True,
    )
    assert decision.domain == AgentDomain.DATA_ANALYST
    assert decision.fallback_triggered is True
    assert decision.selected_provider == decision.fallback_chain[1]
    assert decision.cost_usd == 0.0


def test_fastmcp_registered_tools_and_ast_inspector() -> None:
    tools = get_registered_tools_metadata()
    tool_names = {t["name"] for t in tools}
    assert tool_names == {
        "inspect_python_ast",
        "run_pytest_in_sandbox",
        "search_research_corpus",
        "verify_claim_grounding",
        "inspect_sqlite_schema",
        "execute_sqlite_query",
        "scan_code_security_owasp",
        "analyze_contract_clauses",
        "correlate_sre_incident_logs",
        "simulate_finops_arbitrage",
    }

    bad_code = "def avg(vals, acc=[]):\n    return sum(vals) / len(vals)\n"
    ast_report = inspect_python_ast(bad_code)
    assert ast_report["valid_syntax"] is True
    assert ast_report["function_count"] == 1
    assert any("mutable_default_argument" in b for b in ast_report["potential_bugs"])
    assert any("unguarded_division" in b for b in ast_report["potential_bugs"])


def test_enterprise_mcp_tools_and_dispatcher() -> None:
    sec = scan_code_security_owasp(
        'API_KEY = "sk-live-secret-11223344"\n'
        'cur.execute(f"SELECT * FROM t WHERE id={x}")\n'
    )
    assert sec["vulnerability_count"] == 2
    assert "os.environ.get" in sec["auto_patched_code"]

    legal = analyze_contract_clauses("Vendor accepts unlimited liability.")
    assert legal["flagged_count"] == 1
    assert legal["overall_risk_score"] >= 20

    sre = correlate_sre_incident_logs("ERROR ConnectionPoolExhausted 2200ms\nCRITICAL OOMKilled")
    assert len(sre["remediation_commands"]) >= 2

    fin = simulate_finops_arbitrage(monthly_requests=100000, current_model="gpt-4o")
    assert fin["annual_savings_usd"] > 0

    dispatched = invoke_registered_tool("inspect_python_ast", {"source_code": "def f():\n    return 1\n"})
    assert dispatched["valid_syntax"] is True


def test_corpus_search_and_grounding_verifier() -> None:
    docs = search_research_corpus("LangGraph cyclic state self-healing", top_k=3)
    assert len(docs) == 3
    assert docs[0]["doc_id"] == "DOC-01"

    supported = verify_claim_grounding(
        "Stateful cyclic graphs model multi-step agent reasoning with bounded retries [DOC-01].",
        docs,
    )
    assert supported["supported"] is True

    unsupported = verify_claim_grounding(
        "Quantum GPUs magically deploy databases without schemas.",
        docs,
    )
    assert unsupported["supported"] is False


def test_sqlite_mcp_tools_read_only_and_traceback(tmp_path) -> None:
    db_path = create_sample_analytics_db(tmp_path / "test.db")
    schema = inspect_sqlite_schema(str(db_path))
    assert "agent_runs" in schema["tables"]
    assert "deployments" in schema["tables"]
    assert "incidents" in schema["tables"]

    bad_res = execute_sqlite_query(str(db_path), "SELECT nonexistent_col FROM agent_runs")
    assert bad_res["succeeded"] is False
    assert "OperationalError" in (bad_res["error"] or "")

    mutating = execute_sqlite_query(str(db_path), "DROP TABLE agent_runs")
    assert mutating["succeeded"] is False
    assert "SecurityError" in (mutating["error"] or "")

    good_res = execute_sqlite_query(str(db_path), "SELECT COUNT(*) AS cnt FROM agent_runs")
    assert good_res["succeeded"] is True
    assert good_res["rows"][0]["cnt"] == 16
