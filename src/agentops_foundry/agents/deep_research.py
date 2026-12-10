"""Agent #2: Multi-Agent Deep Research & Adversarial Citation Critic Pipeline."""

from __future__ import annotations

import html
import re
import shutil
import subprocess
import tempfile
from pathlib import Path
from typing import Any, TypedDict

from langgraph.graph import END, START, StateGraph

from agentops_foundry.mcp_hub.server import search_research_corpus, verify_claim_grounding
from agentops_foundry.models import (
    AgentDomain,
    Citation,
    ClaimVerification,
    ResearchReportResult,
    ResearchRequest,
)
from agentops_foundry.router.gateway import MultiProviderRouter
from agentops_foundry.trace import TraceCollector


class ResearchState(TypedDict):
    query: str
    top_k: int
    max_revisions: int
    inject_ungrounded_claim: bool
    export_dir: str
    sub_queries: list[str]
    retrieved_docs: list[dict[str, Any]]
    draft_claims: list[str]
    rejected_claims: list[str]
    total_rejected_caught: int
    claim_verifications: list[dict[str, Any]]
    grounding_score: float
    revision: int
    markdown_report: str
    exported_md_path: str | None
    exported_html_path: str | None


class DeepResearchAgent:
    """LangGraph planner -> retriever -> synthesizer -> adversarial critic -> pandoc exporter."""

    def __init__(self, router: MultiProviderRouter | None = None) -> None:
        self.router = router or MultiProviderRouter()

    def _build_graph(self, tracer: TraceCollector) -> Any:
        def planner_node(state: ResearchState) -> dict[str, Any]:
            with tracer.span("planner_node", query=state["query"]):
                q = state["query"].strip()
                sub_queries = [
                    f"{q} architecture orchestration langgraph",
                    f"{q} verification critic grounding observability",
                    f"{q} mcp tools routing sql code repair",
                ]
                return {"sub_queries": sub_queries}

        def retriever_node(state: ResearchState) -> dict[str, Any]:
            with tracer.span("retriever_node", sub_query_count=len(state["sub_queries"])):
                merged: dict[str, dict[str, Any]] = {}
                for sub_q in [state["query"], *state["sub_queries"]]:
                    hits = search_research_corpus(
                        sub_q,
                        top_k=state["top_k"],
                        extra_docs_dir=state["export_dir"],
                    )
                    for doc in hits:
                        doc_id = doc["doc_id"]
                        if (
                            doc_id not in merged
                            or doc["relevance_score"] > merged[doc_id]["relevance_score"]
                        ):
                            merged[doc_id] = doc

                ranked = sorted(
                    merged.values(),
                    key=lambda d: d["relevance_score"],
                    reverse=True,
                )[: max(state["top_k"], 3)]
                return {"retrieved_docs": ranked}

        def synthesizer_node(state: ResearchState) -> dict[str, Any]:
            rev = state["revision"] + 1
            with tracer.span("synthesizer_node", revision=rev):
                if rev == 1:
                    claims: list[str] = []
                    for doc in state["retrieved_docs"]:
                        sentences = [
                            s.strip().rstrip(".")
                            for s in re.split(r"\.\s+", doc["content"].strip())
                            if s.strip()
                        ]
                        lead = sentences[0] if sentences else doc["content"].strip().rstrip(".")
                        claims.append(f"{lead} [{doc['doc_id']}].")

                    if state["inject_ungrounded_claim"]:
                        claims.append(
                            "Proprietary quantum accelerators automatically reduce LLM inference latency by 99.4% without routing."
                        )
                else:
                    rejected_set = set(state["rejected_claims"])
                    claims = [c for c in state["draft_claims"] if c not in rejected_set]

                return {
                    "draft_claims": claims,
                    "revision": rev,
                }

        def critic_node(state: ResearchState) -> dict[str, Any]:
            with tracer.span("critic_node", revision=state["revision"]):
                verifications: list[dict[str, Any]] = []
                rejected: list[str] = []
                for claim in state["draft_claims"]:
                    check = verify_claim_grounding(claim, state["retrieved_docs"])
                    verifications.append(
                        {
                            "claim": claim,
                            "cited_doc_ids": check["cited_doc_ids"],
                            "supported": check["supported"],
                            "overlap_score": check["overlap_score"],
                            "reason": check["reason"],
                        }
                    )
                    if not check["supported"]:
                        rejected.append(claim)

                supported_count = sum(1 for v in verifications if v["supported"])
                total = max(1, len(verifications))
                score = round(supported_count / total, 3)

                return {
                    "claim_verifications": verifications,
                    "rejected_claims": rejected,
                    "total_rejected_caught": state["total_rejected_caught"] + len(rejected),
                    "grounding_score": score,
                }

        def critic_gate(state: ResearchState) -> str:
            if state["rejected_claims"] and state["revision"] < state["max_revisions"]:
                return "synthesizer"
            return "exporter"

        def exporter_node(state: ResearchState) -> dict[str, Any]:
            with tracer.span("exporter_node", grounding_score=state["grounding_score"]):
                export_path = Path(state["export_dir"])
                export_path.mkdir(parents=True, exist_ok=True)

                sub_q_md = "\n".join(f"- {sq}" for sq in state["sub_queries"])
                findings_md = "\n".join(f"- {c}" for c in state["draft_claims"])
                refs_md = "\n".join(
                    f"- **[{d['doc_id']}] {d['title']}** (`{d['source']}`, score={d['relevance_score']})"
                    for d in state["retrieved_docs"]
                )
                critic_md = (
                    f"- **Revisions Taken:** {state['revision']}\n"
                    f"- **Rejected Claims Pruned:** {state['total_rejected_caught']}\n"
                    f"- **Final Grounding Score:** {state['grounding_score']:.2%}\n"
                )
                report = (
                    f"# Deep Research Briefing: {state['query']}\n\n"
                    f"## 1. Planned Sub-Queries\n{sub_q_md}\n\n"
                    f"## 2. Verified Synthesis\n{findings_md}\n\n"
                    f"## 3. Adversarial Critic Audit\n{critic_md}\n"
                    f"## 4. Source Bibliography\n{refs_md}\n"
                )

                md_file = export_path / "research_briefing.md"
                md_file.write_text(report, encoding="utf-8")

                html_file = export_path / "research_briefing.html"
                html_file_str: str | None = None
                pandoc_bin = shutil.which("pandoc")
                if pandoc_bin:
                    proc = subprocess.run(
                        [
                            pandoc_bin,
                            str(md_file),
                            "-f",
                            "markdown",
                            "-t",
                            "html5",
                            "--standalone",
                            "--metadata",
                            f"title=Research Briefing: {state['query']}",
                            "-o",
                            str(html_file),
                        ],
                        capture_output=True,
                        text=True,
                        timeout=20,
                    )
                    if proc.returncode == 0 and html_file.exists():
                        html_file_str = str(html_file)

                if html_file_str is None:
                    escaped_title = html.escape(f"Research Briefing: {state['query']}")
                    escaped_body = html.escape(report)
                    fallback_html = (
                        "<!DOCTYPE html>\n"
                        "<html lang=\"en\">\n"
                        f"<head><meta charset=\"utf-8\" /><title>{escaped_title}</title></head>\n"
                        f"<body><pre style=\"font-family:system-ui,sans-serif;white-space:pre-wrap;max-width:52rem;margin:2rem auto;line-height:1.6;\">{escaped_body}</pre></body>\n"
                        "</html>\n"
                    )
                    html_file.write_text(fallback_html, encoding="utf-8")
                    html_file_str = str(html_file)

                return {
                    "markdown_report": report,
                    "exported_md_path": str(md_file),
                    "exported_html_path": html_file_str,
                }

        graph = StateGraph(ResearchState)
        graph.add_node("planner", planner_node)
        graph.add_node("retriever", retriever_node)
        graph.add_node("synthesizer", synthesizer_node)
        graph.add_node("critic", critic_node)
        graph.add_node("exporter", exporter_node)

        graph.add_edge(START, "planner")
        graph.add_edge("planner", "retriever")
        graph.add_edge("retriever", "synthesizer")
        graph.add_edge("synthesizer", "critic")
        graph.add_conditional_edges(
            "critic",
            critic_gate,
            {"synthesizer": "synthesizer", "exporter": "exporter"},
        )
        graph.add_edge("exporter", END)
        return graph.compile()

    def run(self, request: ResearchRequest) -> ResearchReportResult:
        export_dir = (
            Path(request.export_dir)
            if request.export_dir
            else Path(tempfile.mkdtemp(prefix="agentops_research_"))
        )

        routing = self.router.route(
            f"Deep research report with adversarial citation verification: {request.query}",
            domain_override=AgentDomain.DEEP_RESEARCH,
        )
        tracer = TraceCollector("DeepResearchAgent")
        compiled = self._build_graph(tracer)

        initial_state: ResearchState = {
            "query": request.query,
            "top_k": request.top_k,
            "max_revisions": request.max_revisions,
            "inject_ungrounded_claim": request.inject_ungrounded_claim,
            "export_dir": str(export_dir),
            "sub_queries": [],
            "retrieved_docs": [],
            "draft_claims": [],
            "rejected_claims": [],
            "total_rejected_caught": 0,
            "claim_verifications": [],
            "grounding_score": 0.0,
            "revision": 0,
            "markdown_report": "",
            "exported_md_path": None,
            "exported_html_path": None,
        }
        final_state: ResearchState = compiled.invoke(initial_state)

        citations = [
            Citation(
                doc_id=d["doc_id"],
                title=d["title"],
                source=d["source"],
                relevance_score=float(d["relevance_score"]),
                excerpt=d["content"][:180],
            )
            for d in final_state["retrieved_docs"]
        ]
        verifications = [ClaimVerification(**v) for v in final_state["claim_verifications"]]

        return ResearchReportResult(
            query=request.query,
            sub_queries=final_state["sub_queries"],
            verified_citations=citations,
            claim_verifications=verifications,
            rejected_claims_count=final_state["total_rejected_caught"],
            revisions_taken=final_state["revision"],
            grounding_score=final_state["grounding_score"],
            markdown_report=final_state["markdown_report"],
            exported_md_path=final_state["exported_md_path"],
            exported_html_path=final_state["exported_html_path"],
            routing=routing,
            trace=tracer.to_trace(),
        )
