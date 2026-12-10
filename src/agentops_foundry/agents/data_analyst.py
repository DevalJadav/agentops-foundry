"""Agent #3: Self-Healing Data Analyst & SQL/Pandas Sandbox Agent."""

from __future__ import annotations

import difflib
import re
import sqlite3
import tempfile
from pathlib import Path
from typing import Any, TypedDict

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from langgraph.graph import END, START, StateGraph

from agentops_foundry.mcp_hub.server import execute_sqlite_query, inspect_sqlite_schema
from agentops_foundry.models import (
    AgentDomain,
    DataAnalysisRequest,
    DataAnalysisResult,
    QueryAttempt,
)
from agentops_foundry.router.gateway import MultiProviderRouter
from agentops_foundry.trace import TraceCollector


class DataAnalystState(TypedDict):
    question: str
    db_path: str
    max_retries: int
    simulate_initial_schema_error: bool
    chart_output_path: str
    schema_info: dict[str, Any]
    current_sql: str
    target_table: str
    attempts: int
    succeeded: bool
    last_error: str | None
    attempt_history: list[dict[str, Any]]
    columns: list[str]
    rows: list[dict[str, Any]]
    statistical_summary: dict[str, Any]
    chart_path: str | None


def create_sample_analytics_db(db_path: str | Path | None = None) -> Path:
    """Create and seed a realistic telemetry SQLite database for data analysis and self-healing tests."""
    if db_path is None:
        tmp_dir = Path(tempfile.mkdtemp(prefix="agentops_sql_"))
        path = tmp_dir / "telemetry.db"
    else:
        path = Path(db_path)
        path.parent.mkdir(parents=True, exist_ok=True)

    if path.exists():
        path.unlink()

    conn = sqlite3.connect(path)
    try:
        cur = conn.cursor()
        cur.executescript(
            """
            CREATE TABLE agent_runs (
                run_id INTEGER PRIMARY KEY,
                team_name TEXT NOT NULL,
                agent_type TEXT NOT NULL,
                provider TEXT NOT NULL,
                latency_ms REAL NOT NULL,
                total_tokens INTEGER NOT NULL,
                cost_usd REAL NOT NULL,
                succeeded INTEGER NOT NULL,
                created_at TEXT NOT NULL
            );

            CREATE TABLE deployments (
                deployment_id INTEGER PRIMARY KEY,
                service_name TEXT NOT NULL,
                environment TEXT NOT NULL,
                uptime_pct REAL NOT NULL,
                error_rate_pct REAL NOT NULL,
                deployed_at TEXT NOT NULL
            );

            CREATE TABLE incidents (
                incident_id INTEGER PRIMARY KEY,
                service_name TEXT NOT NULL,
                severity TEXT NOT NULL,
                mttr_minutes REAL NOT NULL,
                root_cause TEXT NOT NULL,
                resolved INTEGER NOT NULL
            );
            """
        )

        runs_data = [
            (1, "Platform", "code_fix", "local-free-reasoning", 185.4, 1420, 0.0, 1, "2026-12-01"),
            (2, "Platform", "code_fix", "local-free-reasoning", 210.2, 1680, 0.0, 1, "2026-12-02"),
            (3, "Platform", "data_analyst", "local-free-fast", 112.8, 890, 0.0, 1, "2026-12-03"),
            (4, "Platform", "deep_research", "local-free-reasoning", 260.0, 2150, 0.0, 1, "2026-12-04"),
            (5, "Core-AI", "code_fix", "local-free-reasoning", 320.5, 2410, 0.0, 1, "2026-12-01"),
            (6, "Core-AI", "deep_research", "local-free-reasoning", 295.1, 2320, 0.0, 1, "2026-12-02"),
            (7, "Core-AI", "data_analyst", "local-free-reasoning", 174.0, 1340, 0.0, 1, "2026-12-03"),
            (8, "Core-AI", "code_fix", "ollama-local", 410.0, 2900, 0.0, 0, "2026-12-04"),
            (9, "Data-Eng", "data_analyst", "local-free-reasoning", 142.3, 1180, 0.0, 1, "2026-12-01"),
            (10, "Data-Eng", "data_analyst", "local-free-fast", 98.7, 760, 0.0, 1, "2026-12-02"),
            (11, "Data-Eng", "deep_research", "local-free-reasoning", 224.6, 1790, 0.0, 1, "2026-12-03"),
            (12, "Data-Eng", "data_analyst", "local-free-reasoning", 156.2, 1290, 0.0, 1, "2026-12-04"),
            (13, "Security", "code_fix", "local-free-reasoning", 275.8, 1980, 0.0, 1, "2026-12-01"),
            (14, "Security", "deep_research", "local-free-reasoning", 310.4, 2450, 0.0, 1, "2026-12-02"),
            (15, "Security", "code_fix", "local-free-fast", 140.2, 990, 0.0, 1, "2026-12-03"),
            (16, "Security", "data_analyst", "local-free-reasoning", 190.0, 1410, 0.0, 1, "2026-12-04"),
        ]
        cur.executemany(
            "INSERT INTO agent_runs VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
            runs_data,
        )

        deployments_data = [
            (1, "router-gateway", "prod", 99.98, 0.12, "2026-12-01"),
            (2, "mcp-hub", "prod", 99.95, 0.18, "2026-12-02"),
            (3, "code-fix-worker", "prod", 99.82, 0.45, "2026-12-03"),
            (4, "research-critic", "staging", 99.60, 0.85, "2026-12-04"),
            (5, "sql-analyst", "prod", 99.91, 0.24, "2026-12-05"),
        ]
        cur.executemany(
            "INSERT INTO deployments VALUES (?, ?, ?, ?, ?, ?)",
            deployments_data,
        )

        incidents_data = [
            (1, "router-gateway", "SEV-2", 14.5, "Transient upstream timeout", 1),
            (2, "code-fix-worker", "SEV-3", 22.0, "Pytest sandbox lock", 1),
            (3, "sql-analyst", "SEV-2", 9.5, "Schema column rename", 1),
            (4, "research-critic", "SEV-3", 18.0, "Missing Drive metadata", 1),
            (5, "mcp-hub", "SEV-1", 31.0, "Connection pool saturation", 1),
        ]
        cur.executemany(
            "INSERT INTO incidents VALUES (?, ?, ?, ?, ?, ?)",
            incidents_data,
        )
        conn.commit()
    finally:
        conn.close()

    return path


_COLUMN_SYNONYMS: dict[str, str] = {
    "department": "team_name",
    "team": "team_name",
    "org": "team_name",
    "duration_ms": "latency_ms",
    "response_time": "latency_ms",
    "tokens": "total_tokens",
    "agent": "agent_type",
    "service": "service_name",
    "uptime": "uptime_pct",
    "error_rate": "error_rate_pct",
    "resolution_minutes": "mttr_minutes",
    "duration_minutes": "mttr_minutes",
    "downtime_min": "mttr_minutes",
}


def _plan_initial_query(question: str, simulate_error: bool) -> tuple[str, str]:
    lower = question.lower()
    if "incident" in lower or "mttr" in lower or "severity" in lower:
        table = "incidents"
        if simulate_error:
            sql = (
                "SELECT severity, ROUND(AVG(resolution_minutes), 2) AS avg_mttr_min, "
                "COUNT(*) AS incident_count FROM incidents GROUP BY severity ORDER BY avg_mttr_min DESC"
            )
        else:
            sql = (
                "SELECT severity, ROUND(AVG(mttr_minutes), 2) AS avg_mttr_min, "
                "COUNT(*) AS incident_count FROM incidents GROUP BY severity ORDER BY avg_mttr_min DESC"
            )
        return table, sql

    if "deployment" in lower or "uptime" in lower or "error rate" in lower:
        table = "deployments"
        if simulate_error:
            sql = (
                "SELECT service, ROUND(AVG(uptime_pct), 2) AS avg_uptime_pct, "
                "ROUND(AVG(error_rate_pct), 2) AS avg_error_rate_pct FROM deployments GROUP BY service ORDER BY avg_uptime_pct DESC"
            )
        else:
            sql = (
                "SELECT service_name, ROUND(AVG(uptime_pct), 2) AS avg_uptime_pct, "
                "ROUND(AVG(error_rate_pct), 2) AS avg_error_rate_pct FROM deployments GROUP BY service_name ORDER BY avg_uptime_pct DESC"
            )
        return table, sql

    if "agent_type" in lower or "agent type" in lower or "by agent" in lower:
        table = "agent_runs"
        if simulate_error:
            sql = (
                "SELECT agent, ROUND(AVG(duration_ms), 2) AS avg_latency_ms, "
                "SUM(total_tokens) AS sum_tokens, COUNT(*) AS run_count "
                "FROM agent_runs GROUP BY agent ORDER BY avg_latency_ms DESC"
            )
        else:
            sql = (
                "SELECT agent_type, ROUND(AVG(latency_ms), 2) AS avg_latency_ms, "
                "SUM(total_tokens) AS sum_tokens, COUNT(*) AS run_count "
                "FROM agent_runs GROUP BY agent_type ORDER BY avg_latency_ms DESC"
            )
        return table, sql

    # Default: team analytics on agent_runs
    table = "agent_runs"
    if simulate_error:
        sql = (
            "SELECT department, ROUND(AVG(duration_ms), 2) AS avg_latency_ms, "
            "SUM(total_tokens) AS sum_tokens, COUNT(*) AS run_count "
            "FROM agent_runs GROUP BY department ORDER BY avg_latency_ms DESC"
        )
    else:
        sql = (
            "SELECT team_name, ROUND(AVG(latency_ms), 2) AS avg_latency_ms, "
            "SUM(total_tokens) AS sum_tokens, COUNT(*) AS run_count "
            "FROM agent_runs GROUP BY team_name ORDER BY avg_latency_ms DESC"
        )
    return table, sql


def _repair_sql_from_error(
    sql: str,
    error_msg: str,
    schema_info: dict[str, Any],
    target_table: str,
) -> tuple[str, str]:
    tables = schema_info.get("tables", {})
    valid_cols: list[str] = []
    if target_table in tables:
        valid_cols = [c["name"] for c in tables[target_table]["columns"]]
    else:
        for tbl_meta in tables.values():
            valid_cols.extend(c["name"] for c in tbl_meta["columns"])

    match = re.search(r"no such column:\s*([A-Za-z0-9_.]+)", error_msg)
    if match:
        bad_col = match.group(1).split(".")[-1]
        replacement = _COLUMN_SYNONYMS.get(bad_col)
        if replacement not in valid_cols:
            fuzzy = difflib.get_close_matches(bad_col, valid_cols, n=1, cutoff=0.4)
            replacement = fuzzy[0] if fuzzy else (valid_cols[0] if valid_cols else bad_col)

        repaired = re.sub(rf"\b{re.escape(bad_col)}\b", replacement, sql)
        return (
            repaired,
            f"Mapped nonexistent column `{bad_col}` -> verified schema column `{replacement}`.",
        )

    tbl_match = re.search(r"no such table:\s*([A-Za-z0-9_]+)", error_msg)
    if tbl_match and tables:
        bad_tbl = tbl_match.group(1)
        fuzzy_tbl = difflib.get_close_matches(bad_tbl, list(tables.keys()), n=1, cutoff=0.3)
        replacement_tbl = fuzzy_tbl[0] if fuzzy_tbl else next(iter(tables.keys()))
        repaired = re.sub(rf"\b{re.escape(bad_tbl)}\b", replacement_tbl, sql)
        return (
            repaired,
            f"Mapped nonexistent table `{bad_tbl}` -> verified table `{replacement_tbl}`.",
        )

    return sql, "Attempted generic SQL cleanup."


class DataAnalystAgent:
    """LangGraph self-healing SQLite + Pandas + Matplotlib analytical agent."""

    def __init__(self, router: MultiProviderRouter | None = None) -> None:
        self.router = router or MultiProviderRouter()

    def _build_graph(self, tracer: TraceCollector) -> Any:
        def schema_node(state: DataAnalystState) -> dict[str, Any]:
            with tracer.span("schema_node", db_path=state["db_path"]):
                schema = inspect_sqlite_schema(state["db_path"])
                return {"schema_info": schema}

        def sql_gen_node(state: DataAnalystState) -> dict[str, Any]:
            with tracer.span("sql_gen_node", question=state["question"]):
                target_table, initial_sql = _plan_initial_query(
                    state["question"],
                    state["simulate_initial_schema_error"],
                )
                return {
                    "target_table": target_table,
                    "current_sql": initial_sql,
                }

        def execute_sql_node(state: DataAnalystState) -> dict[str, Any]:
            attempt_num = state["attempts"] + 1
            with tracer.span("execute_sql_node", attempt=attempt_num):
                res = execute_sqlite_query(state["db_path"], state["current_sql"])
                history = list(state["attempt_history"])
                history.append(
                    {
                        "attempt": attempt_num,
                        "sql": state["current_sql"],
                        "succeeded": res["succeeded"],
                        "error": res["error"],
                        "repair_note": None,
                        "row_count": res["row_count"],
                    }
                )
                return {
                    "attempts": attempt_num,
                    "succeeded": res["succeeded"],
                    "last_error": res["error"],
                    "attempt_history": history,
                    "columns": res["columns"],
                    "rows": res["rows"],
                }

        def heal_sql_node(state: DataAnalystState) -> dict[str, Any]:
            with tracer.span("heal_sql_node", error=state["last_error"]):
                repaired_sql, note = _repair_sql_from_error(
                    state["current_sql"],
                    state["last_error"] or "",
                    state["schema_info"],
                    state["target_table"],
                )
                history = list(state["attempt_history"])
                if history:
                    history[-1]["repair_note"] = note
                return {
                    "current_sql": repaired_sql,
                    "attempt_history": history,
                }

        def check_sql_execution(state: DataAnalystState) -> str:
            if state["succeeded"]:
                return "visualize"
            if state["attempts"] < state["max_retries"]:
                return "heal_sql"
            return "visualize"

        def visualize_and_summarize_node(state: DataAnalystState) -> dict[str, Any]:
            with tracer.span("visualize_and_summarize_node", row_count=len(state["rows"])):
                rows = state["rows"]
                if not rows:
                    return {
                        "statistical_summary": {"row_count": 0, "error": state["last_error"]},
                        "chart_path": None,
                    }

                df = pd.DataFrame(rows)
                numeric_cols = df.select_dtypes(include="number").columns.tolist()
                label_cols = [c for c in df.columns if c not in numeric_cols]
                label_col = label_cols[0] if label_cols else df.columns[0]
                metric_col = numeric_cols[0] if numeric_cols else df.columns[-1]

                summary: dict[str, Any] = {
                    "row_count": int(len(df)),
                    "label_column": label_col,
                    "primary_metric": metric_col,
                    "metrics": {},
                }
                for col in numeric_cols:
                    summary["metrics"][col] = {
                        "mean": round(float(df[col].mean()), 3),
                        "min": round(float(df[col].min()), 3),
                        "max": round(float(df[col].max()), 3),
                    }

                chart_file = Path(state["chart_output_path"])
                chart_file.parent.mkdir(parents=True, exist_ok=True)

                fig, ax = plt.subplots(figsize=(7.5, 4.2), dpi=130)
                fig.patch.set_facecolor("#0f172a")
                ax.set_facecolor("#1e293b")

                x_labels = df[label_col].astype(str).tolist()
                y_vals = pd.to_numeric(df[metric_col], errors="coerce").fillna(0.0).tolist()
                bars = ax.bar(x_labels, y_vals, color="#38bdf8", edgecolor="#0284c7", width=0.55)

                ax.set_title(state["question"][:68], color="#f8fafc", fontsize=11, pad=12)
                ax.set_xlabel(label_col, color="#cbd5e1", fontsize=9)
                ax.set_ylabel(metric_col, color="#cbd5e1", fontsize=9)
                ax.tick_params(colors="#cbd5e1", labelsize=9)
                ax.grid(axis="y", linestyle="--", alpha=0.25, color="#94a3b8")
                for bar in bars:
                    height = bar.get_height()
                    ax.annotate(
                        f"{height:.1f}",
                        xy=(bar.get_x() + bar.get_width() / 2, height),
                        xytext=(0, 3),
                        textcoords="offset points",
                        ha="center",
                        va="bottom",
                        color="#e2e8f0",
                        fontsize=8,
                    )
                plt.tight_layout()
                fig.savefig(chart_file)
                plt.close(fig)

                return {
                    "statistical_summary": summary,
                    "chart_path": str(chart_file),
                }

        graph = StateGraph(DataAnalystState)
        graph.add_node("schema", schema_node)
        graph.add_node("sql_gen", sql_gen_node)
        graph.add_node("execute_sql", execute_sql_node)
        graph.add_node("heal_sql", heal_sql_node)
        graph.add_node("visualize", visualize_and_summarize_node)

        graph.add_edge(START, "schema")
        graph.add_edge("schema", "sql_gen")
        graph.add_edge("sql_gen", "execute_sql")
        graph.add_conditional_edges(
            "execute_sql",
            check_sql_execution,
            {"heal_sql": "heal_sql", "visualize": "visualize"},
        )
        graph.add_edge("heal_sql", "execute_sql")
        graph.add_edge("visualize", END)
        return graph.compile()

    def run(self, request: DataAnalysisRequest) -> DataAnalysisResult:
        db_path = (
            Path(request.db_path)
            if request.db_path
            else create_sample_analytics_db()
        )
        chart_path = (
            Path(request.chart_output_path)
            if request.chart_output_path
            else Path(tempfile.mkdtemp(prefix="agentops_chart_")) / "analysis_chart.png"
        )

        routing = self.router.route(
            f"Analyze SQLite telemetry and generate matplotlib chart: {request.question}",
            domain_override=AgentDomain.DATA_ANALYST,
        )
        tracer = TraceCollector("DataAnalystAgent")
        compiled = self._build_graph(tracer)

        initial_state: DataAnalystState = {
            "question": request.question,
            "db_path": str(db_path),
            "max_retries": request.max_retries,
            "simulate_initial_schema_error": request.simulate_initial_schema_error,
            "chart_output_path": str(chart_path),
            "schema_info": {},
            "current_sql": "",
            "target_table": "agent_runs",
            "attempts": 0,
            "succeeded": False,
            "last_error": None,
            "attempt_history": [],
            "columns": [],
            "rows": [],
            "statistical_summary": {},
            "chart_path": None,
        }
        final_state: DataAnalystState = compiled.invoke(initial_state)

        attempts = [QueryAttempt(**item) for item in final_state["attempt_history"]]
        healed_from_error = any(not a.succeeded for a in attempts) and final_state["succeeded"]

        return DataAnalysisResult(
            question=request.question,
            db_path=str(db_path),
            healed_sql=final_state["current_sql"],
            attempts_taken=final_state["attempts"],
            healed_from_error=healed_from_error,
            attempt_history=attempts,
            columns=final_state["columns"],
            result_rows=final_state["rows"],
            statistical_summary=final_state["statistical_summary"],
            chart_path=final_state["chart_path"],
            routing=routing,
            trace=tracer.to_trace(),
        )
