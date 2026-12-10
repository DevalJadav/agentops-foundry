"""Tests for Agent #2: Deep Research & Adversarial Citation Critic Pipeline."""

from __future__ import annotations

from pathlib import Path

from agentops_foundry.agents.deep_research import DeepResearchAgent
from agentops_foundry.models import ResearchRequest


def test_deep_research_clean_run_and_pandoc_export(tmp_path) -> None:
    agent = DeepResearchAgent()
    res = agent.run(
        ResearchRequest(
            query="LangGraph cyclic orchestration and FastMCP tool integration",
            top_k=4,
            max_revisions=2,
            inject_ungrounded_claim=False,
            export_dir=str(tmp_path),
        )
    )

    assert len(res.sub_queries) == 3
    assert len(res.verified_citations) >= 3
    assert res.rejected_claims_count == 0
    assert res.revisions_taken == 1
    assert res.grounding_score == 1.0
    assert res.exported_md_path is not None and Path(res.exported_md_path).exists()
    assert res.exported_html_path is not None and Path(res.exported_html_path).exists()


def test_deep_research_critic_rejects_and_prunes_ungrounded_claim(tmp_path) -> None:
    agent = DeepResearchAgent()
    res = agent.run(
        ResearchRequest(
            query="Adversarial citation grounding and multi-provider routing",
            top_k=4,
            max_revisions=2,
            inject_ungrounded_claim=True,
            export_dir=str(tmp_path),
        )
    )

    assert res.rejected_claims_count >= 1
    assert res.revisions_taken == 2
    assert res.grounding_score == 1.0
    assert "quantum accelerators" not in res.markdown_report.lower()
    assert res.routing.cost_usd == 0.0
    assert any(s.name == "critic_node" for s in res.trace.spans)
