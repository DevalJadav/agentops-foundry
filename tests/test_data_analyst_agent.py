"""Tests for Agent #3: Self-Healing Data Analyst & SQL/Pandas Sandbox Agent."""

from __future__ import annotations

from pathlib import Path

import pytest

from agentops_foundry.agents.data_analyst import (
    DataAnalystAgent,
    create_sample_analytics_db,
)
from agentops_foundry.models import DataAnalysisRequest


@pytest.mark.parametrize(
    "question",
    [
        "Compare average agent latency and total tokens by team",
        "Show deployment uptime and error rate across services",
        "Analyze incident count and average MTTR minutes by severity",
        "Compare latency and tokens by agent type",
    ],
)
def test_data_analyst_self_heals_sql_and_generates_chart(tmp_path, question: str) -> None:
    db_path = create_sample_analytics_db(tmp_path / "telemetry.db")
    chart_file = tmp_path / "chart.png"

    agent = DataAnalystAgent()
    res = agent.run(
        DataAnalysisRequest(
            question=question,
            db_path=str(db_path),
            max_retries=3,
            simulate_initial_schema_error=True,
            chart_output_path=str(chart_file),
        )
    )

    assert res.healed_from_error is True
    assert res.attempts_taken >= 2
    assert res.attempt_history[0].succeeded is False
    assert "OperationalError" in (res.attempt_history[0].error or "")
    assert res.attempt_history[-1].succeeded is True
    assert len(res.result_rows) > 0
    assert res.statistical_summary["row_count"] == len(res.result_rows)
    assert res.chart_path is not None and Path(res.chart_path).exists()
    assert Path(res.chart_path).stat().st_size > 1000
    assert res.routing.cost_usd == 0.0
