"""Tests for Agent #1: Autonomous CI / Code-Fix & PR Review Agent."""

from __future__ import annotations

import pytest

from agentops_foundry.agents.code_fix import (
    SCENARIO_TEMPLATES,
    CodeFixAgent,
    create_buggy_sandbox_scenario,
)
from agentops_foundry.mcp_hub.server import run_pytest_in_sandbox
from agentops_foundry.models import CodeFixRequest


@pytest.mark.parametrize("scenario_id", list(SCENARIO_TEMPLATES.keys()))
def test_code_fix_agent_heals_all_scenarios(tmp_path, scenario_id: str) -> None:
    workdir, module_path, bug_desc = create_buggy_sandbox_scenario(
        scenario_id=scenario_id,
        base_dir=tmp_path / scenario_id,
    )

    pre_check = run_pytest_in_sandbox(str(workdir))
    assert pre_check["passed"] is False

    agent = CodeFixAgent()
    result = agent.run(
        CodeFixRequest(
            target_file=str(module_path),
            workdir=str(workdir),
            bug_description=bug_desc,
            max_iterations=3,
        )
    )

    assert result.passed is True
    assert result.iterations_taken >= 1
    assert result.iterations_taken <= 3
    assert "--- a/" in result.patch_diff
    assert "+++ b/" in result.patch_diff
    assert "Automated CI Fix Summary (PASSING)" in result.pr_markdown_body
    assert result.routing.cost_usd == 0.0
    assert len(result.trace.spans) >= 4
