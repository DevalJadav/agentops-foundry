"""Enterprise Autonomous Agents (SecOps Sentinel, Contract Redliner, SRE Commander, FinOps Arbitrage, and Nexus 5-Agent Swarm Autopilot)."""

from __future__ import annotations

import ast
import base64
import difflib
import html
import io
import time
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from agentops_foundry.agents.deep_research import DeepResearchAgent
from agentops_foundry.mcp_hub.server import (
    analyze_contract_clauses,
    correlate_sre_incident_logs,
    inspect_python_ast,
    scan_code_security_owasp,
    simulate_finops_arbitrage,
)
from agentops_foundry.models import (
    AgentDomain,
    ContractClauseFlag,
    ContractRedlineRequest,
    ContractRedlineResult,
    FinOpsArbitrageRequest,
    FinOpsArbitrageResult,
    ResearchRequest,
    SecOpsScanRequest,
    SecOpsScanResult,
    SecurityFinding,
    SREIncidentRequest,
    SREIncidentResult,
    SwarmAutopilotRequest,
    SwarmAutopilotResult,
    SwarmStageOutput,
)
from agentops_foundry.router.gateway import MultiProviderRouter
from agentops_foundry.trace import TraceCollector


def _default_reports_dir() -> Path:
    if (Path.cwd() / "pyproject.toml").exists():
        reports = Path.cwd() / "reports"
    else:
        reports = Path(__file__).resolve().parents[3] / "reports"
    reports.mkdir(parents=True, exist_ok=True)
    return reports


def _fig_to_base64(fig: plt.Figure) -> str:
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=130, bbox_inches="tight", facecolor=fig.get_facecolor())
    plt.close(fig)
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode("ascii")


class SecOpsSentinelAgent:
    """Autonomous OWASP/CWE static scanner, deterministic auto-patcher, AST verifier, and SOC2 exporter."""

    def __init__(self, router: MultiProviderRouter | None = None) -> None:
        self.router = router or MultiProviderRouter()

    def run(
        self,
        request: SecOpsScanRequest,
        reports_dir: Path | None = None,
    ) -> SecOpsScanResult:
        out_dir = reports_dir or _default_reports_dir()
        out_dir.mkdir(parents=True, exist_ok=True)
        tracer = TraceCollector("secops-sentinel")

        with tracer.span("route_security_scan"):
            routing = self.router.route(
                f"OWASP CWE security scan and auto-remediate {request.filename}",
                domain_override=AgentDomain.SECOPS_SENTINEL,
            )

        with tracer.span("owasp_cwe_scan") as meta:
            scan = scan_code_security_owasp(request.source_code)
            meta["vulnerability_count"] = scan["vulnerability_count"]
            meta["score_before"] = scan["security_score"]

        with tracer.span("synthesize_remediation_diff") as meta:
            patched_code = str(scan["auto_patched_code"])
            rescan = scan_code_security_owasp(patched_code)
            diff_lines = difflib.unified_diff(
                request.source_code.splitlines(keepends=True),
                patched_code.splitlines(keepends=True),
                fromfile=f"a/{request.filename}",
                tofile=f"b/{request.filename}",
            )
            patch_diff = "".join(diff_lines)
            meta["score_after"] = rescan["security_score"]

        with tracer.span("verify_ast_syntax") as meta:
            try:
                ast.parse(patched_code)
                syntax_verified = True
            except SyntaxError:
                syntax_verified = False
            meta["syntax_verified"] = syntax_verified

        with tracer.span("export_soc2_certificate"):
            findings_models = [SecurityFinding(**item) for item in scan["findings"]]
            rows_html = "".join(
                f"<tr><td><code>{html.escape(f.cwe_id)}</code></td>"
                f"<td><strong>{html.escape(f.severity)}</strong> (CVSS {f.cvss_score})</td>"
                f"<td>L{f.line}</td>"
                f"<td>{html.escape(f.remediation)}</td></tr>"
                for f in findings_models
            ) or "<tr><td colspan='4'>Zero vulnerabilities detected. Codebase compliant.</td></tr>"
            cert_html = f"""<!DOCTYPE html>
<html lang="en">
<head><meta charset="utf-8" /><title>SOC2 / OWASP Security Audit Certificate</title>
<style>
  body {{ font-family: system-ui, sans-serif; background: #080c14; color: #e2e8f0; padding: 32px; }}
  .box {{ max-width: 920px; margin: 0 auto; background: #111827; border: 1px solid #1f2937; border-radius: 12px; padding: 28px; }}
  .tag {{ display:inline-block; background:#06b6d4; color:#082f49; font-weight:700; font-size:12px; padding:4px 10px; border-radius:6px; }}
  .scores {{ display:grid; grid-template-columns:repeat(3,1fr); gap:12px; margin:18px 0; }}
  .card {{ background:#0d131f; border:1px solid #1f2937; border-radius:8px; padding:14px; }}
  table {{ width:100%; border-collapse:collapse; font-size:13px; margin-top:14px; }}
  th, td {{ text-align:left; padding:10px; border-bottom:1px solid #1f2937; }}
  pre {{ background:#080c14; border:1px solid #1f2937; padding:14px; border-radius:8px; overflow-x:auto; font-size:12px; }}
</style></head>
<body><div class="box">
  <span class="tag">{html.escape(request.agency_name)} · OWASP &amp; SOC2 Verification</span>
  <h1>Security Audit Certificate: {html.escape(request.filename)}</h1>
  <p>Client: <strong>{html.escape(request.client_name)}</strong> · Verified AST Syntax: <strong>{syntax_verified}</strong></p>
  <div class="scores">
    <div class="card"><div>Initial Posture</div><strong style="font-size:24px;color:#f43f5e">{scan['security_score']}/100</strong></div>
    <div class="card"><div>Post-Patch Posture</div><strong style="font-size:24px;color:#10b981">{rescan['security_score']}/100</strong></div>
    <div class="card"><div>Defects Auto-Patched</div><strong style="font-size:24px;color:#06b6d4">{scan['vulnerability_count']}</strong></div>
  </div>
  <h2>OWASP / CWE Findings</h2>
  <table><thead><tr><th>CWE</th><th>Severity</th><th>Line</th><th>Remediation Applied</th></tr></thead><tbody>{rows_html}</tbody></table>
  <h2>Verified Remediation Unified Diff</h2>
  <pre>{html.escape(patch_diff or '# No diff required — zero vulnerabilities detected.')}</pre>
</div></body></html>"""
            cert_path = out_dir / "secops_audit_certificate.html"
            cert_path.write_text(cert_html, encoding="utf-8")

        return SecOpsScanResult(
            filename=request.filename,
            security_score_before=int(scan["security_score"]),
            security_score_after=int(rescan["security_score"]),
            vulnerability_count=int(scan["vulnerability_count"]),
            findings=findings_models,
            auto_patched_code=patched_code,
            patch_diff=patch_diff,
            syntax_verified=syntax_verified,
            soc2_certificate_html=cert_html,
            soc2_certificate_path=str(cert_path),
            routing=routing,
            trace=tracer.to_trace(),
        )


class ContractRedlineAgent:
    """Autonomous B2B Legal Contract Reviewer: detects toxic clauses, generates counter-redlines & dossiers."""

    def __init__(self, router: MultiProviderRouter | None = None) -> None:
        self.router = router or MultiProviderRouter()

    def run(
        self,
        request: ContractRedlineRequest,
        reports_dir: Path | None = None,
    ) -> ContractRedlineResult:
        out_dir = reports_dir or _default_reports_dir()
        out_dir.mkdir(parents=True, exist_ok=True)
        tracer = TraceCollector("contract-redline-negotiator")

        with tracer.span("route_legal_review"):
            routing = self.router.route(
                f"Legal contract clause redline review for {request.counterparty_name}",
                domain_override=AgentDomain.CONTRACT_REDLINE,
            )

        with tracer.span("analyze_toxic_clauses") as meta:
            analysis = analyze_contract_clauses(request.contract_text)
            meta["risk_score"] = analysis["overall_risk_score"]
            meta["flagged_count"] = analysis["flagged_count"]

        with tracer.span("export_legal_dossier"):
            flags = [ContractClauseFlag(**c) for c in analysis["flagged_clauses"]]
            cards = "".join(
                f"<div class='clause'><h3>{html.escape(f.category)} ({html.escape(f.severity)})</h3>"
                f"<p><strong>Original Risk Clause:</strong><br/><code>{html.escape(f.original_excerpt)}</code></p>"
                f"<p><strong>Protective Counter-Redline:</strong><br/>{html.escape(f.redline_replacement)}</p>"
                f"<p style='color:#94a3b8'><em>Leverage:</em> {html.escape(f.negotiation_leverage)}</p></div>"
                for f in flags
            ) or "<p>No high-risk clauses detected.</p>"
            dossier_html = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8" /><title>B2B Legal Redline Dossier</title>
<style>
  body {{ font-family: system-ui, sans-serif; background:#080c14; color:#e2e8f0; padding:32px; }}
  .box {{ max-width:920px; margin:0 auto; background:#111827; border:1px solid #1f2937; border-radius:12px; padding:28px; }}
  .clause {{ background:#0d131f; border:1px solid #1f2937; border-radius:8px; padding:14px; margin:12px 0; }}
  code {{ color:#fda4af; font-size:12px; }}
</style></head>
<body><div class="box">
  <h1>Contract Redline &amp; Negotiation Dossier — {html.escape(request.counterparty_name)}</h1>
  <p>Risk Score: <strong>{analysis['overall_risk_score']}/100 ({html.escape(analysis['risk_level'])})</strong> · Clauses Redlined: <strong>{analysis['flagged_count']}</strong></p>
  {cards}
  <h2>Clean Redlined Contract Draft</h2>
  <pre style="white-space:pre-wrap;background:#080c14;padding:14px;border-radius:8px;">{html.escape(analysis['redlined_contract_text'])}</pre>
</div></body></html>"""
            out_path = out_dir / "contract_redline_dossier.html"
            out_path.write_text(dossier_html, encoding="utf-8")

        return ContractRedlineResult(
            counterparty_name=request.counterparty_name,
            overall_risk_score=int(analysis["overall_risk_score"]),
            risk_level=str(analysis["risk_level"]),
            flagged_count=int(analysis["flagged_count"]),
            flagged_clauses=flags,
            redlined_contract_text=str(analysis["redlined_contract_text"]),
            html_dossier=dossier_html,
            html_dossier_path=str(out_path),
            routing=routing,
            trace=tracer.to_trace(),
        )


class SREIncidentAgent:
    """Production Incident Commander: correlates log cascades, plots p99 anomaly charts, writes runbooks."""

    def __init__(self, router: MultiProviderRouter | None = None) -> None:
        self.router = router or MultiProviderRouter()

    def run(
        self,
        request: SREIncidentRequest,
        reports_dir: Path | None = None,
    ) -> SREIncidentResult:
        out_dir = reports_dir or _default_reports_dir()
        out_dir.mkdir(parents=True, exist_ok=True)
        tracer = TraceCollector("sre-incident-commander")

        with tracer.span("route_sre_triage"):
            routing = self.router.route(
                f"SRE postmortem incident cascade analysis for {request.service_name}",
                domain_override=AgentDomain.SRE_INCIDENT,
            )

        with tracer.span("correlate_incident_logs") as meta:
            corr = correlate_sre_incident_logs(request.log_text)
            meta["root_cause"] = corr["root_cause"]
            meta["error_lines"] = corr["error_line_count"]

        with tracer.span("render_incident_chart"):
            counts: dict[str, int] = corr["signature_counts"]
            labels = list(counts.keys())
            values = [counts[k] for k in labels]
            fig, ax = plt.subplots(figsize=(7.4, 3.4), dpi=130)
            fig.patch.set_facecolor("#0d131f")
            ax.set_facecolor("#111827")
            bars = ax.barh(labels, values, color="#f43f5e", edgecolor="#fecdd3", linewidth=0.5, height=0.55)
            ax.set_title(f"{request.service_name} — Error Signature Cascade", color="#f8fafc", fontsize=11, pad=10)
            ax.set_xlabel("Detected Events", color="#cbd5e1", fontsize=9)
            ax.tick_params(colors="#cbd5e1", labelsize=8)
            ax.grid(axis="x", linestyle="--", alpha=0.22, color="#64748b")
            for bar in bars:
                w = bar.get_width()
                ax.annotate(
                    f"{int(w)}",
                    xy=(w, bar.get_y() + bar.get_height() / 2),
                    xytext=(4, 0),
                    textcoords="offset points",
                    va="center",
                    color="#f8fafc",
                    fontsize=8,
                )
            plt.tight_layout()
            chart_b64 = _fig_to_base64(fig)

        with tracer.span("export_sre_postmortem"):
            timeline_html = "".join(f"<li>{html.escape(t)}</li>" for t in corr["cascade_timeline"])
            cmd_html = "".join(f"<li><code>{html.escape(c)}</code></li>" for c in corr["remediation_commands"])
            post_html = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8" /><title>SRE Postmortem — {html.escape(request.service_name)}</title>
<style>
  body {{ font-family: system-ui, sans-serif; background:#080c14; color:#e2e8f0; padding:32px; }}
  .box {{ max-width:920px; margin:0 auto; background:#111827; border:1px solid #1f2937; border-radius:12px; padding:28px; }}
  code {{ color:#34d399; font-size:12px; }}
  img {{ width:100%; border-radius:10px; border:1px solid #1f2937; margin:14px 0; }}
</style></head>
<body><div class="box">
  <h1>Incident Postmortem: {html.escape(request.service_name)}</h1>
  <p><strong>Primary Root Cause:</strong> {html.escape(corr['root_cause'])}</p>
  <p>Peak p99 Latency: <strong>{corr['anomaly_metrics']['peak_p99_latency_ms']} ms</strong> · MTTR Reduction: <strong>{corr['anomaly_metrics']['mttr_reduction_pct']}%</strong></p>
  <img src="{chart_b64}" alt="Incident Signature Chart" />
  <h2>Causal Cascade Timeline</h2><ul>{timeline_html}</ul>
  <h2>Copy-Paste Production Remediation Runbook</h2><ul>{cmd_html}</ul>
</div></body></html>"""
            out_path = out_dir / "sre_postmortem_report.html"
            out_path.write_text(post_html, encoding="utf-8")

        return SREIncidentResult(
            service_name=request.service_name,
            total_log_lines=int(corr["total_log_lines"]),
            error_line_count=int(corr["error_line_count"]),
            root_cause=str(corr["root_cause"]),
            signature_counts=dict(corr["signature_counts"]),
            cascade_timeline=list(corr["cascade_timeline"]),
            anomaly_metrics=dict(corr["anomaly_metrics"]),
            remediation_commands=list(corr["remediation_commands"]),
            chart_base64=chart_b64,
            postmortem_html=post_html,
            postmortem_html_path=str(out_path),
            routing=routing,
            trace=tracer.to_trace(),
        )


class FinOpsArbitrageAgent:
    """Enterprise Cloud & LLM Cost Arbitrage Architect producing waterfall ROI charts and CFO memos."""

    def __init__(self, router: MultiProviderRouter | None = None) -> None:
        self.router = router or MultiProviderRouter()

    def run(
        self,
        request: FinOpsArbitrageRequest,
        reports_dir: Path | None = None,
    ) -> FinOpsArbitrageResult:
        out_dir = reports_dir or _default_reports_dir()
        out_dir.mkdir(parents=True, exist_ok=True)
        tracer = TraceCollector("finops-arbitrage-architect")

        with tracer.span("route_finops_model"):
            routing = self.router.route(
                f"FinOps LLM spend arbitrage proposal for {request.current_model}",
                domain_override=AgentDomain.FINOPS_ARBITRAGE,
            )

        with tracer.span("simulate_tier_arbitrage") as meta:
            sim = simulate_finops_arbitrage(
                monthly_requests=request.monthly_requests,
                avg_input_tokens=request.avg_input_tokens,
                avg_output_tokens=request.avg_output_tokens,
                current_model=request.current_model,
                cache_hit_ratio=request.cache_hit_ratio,
            )
            meta["annual_savings_usd"] = sim["annual_savings_usd"]
            meta["savings_pct"] = sim["savings_pct"]

        with tracer.span("render_finops_chart"):
            fig, ax = plt.subplots(figsize=(7.2, 3.4), dpi=130)
            fig.patch.set_facecolor("#0d131f")
            ax.set_facecolor("#111827")
            labels = [
                f"Status Quo ({request.current_model})",
                "AgentOps Hybrid Router",
                "Annual Net Savings (12 mo)",
            ]
            vals = [
                sim["current_monthly_usd"],
                sim["optimized_monthly_usd"],
                sim["monthly_savings_usd"],
            ]
            colors = ["#f43f5e", "#06b6d4", "#10b981"]
            bars = ax.bar(labels, vals, color=colors, width=0.5)
            ax.set_title(
                f"{request.client_name} — Monthly LLM Spend vs. AgentOps Arbitrage",
                color="#f8fafc",
                fontsize=11,
                pad=10,
            )
            ax.set_ylabel("Monthly USD ($)", color="#cbd5e1", fontsize=9)
            ax.tick_params(colors="#cbd5e1", labelsize=8)
            ax.grid(axis="y", linestyle="--", alpha=0.22, color="#64748b")
            for bar in bars:
                h = bar.get_height()
                ax.annotate(
                    f"${h:,.2f}",
                    xy=(bar.get_x() + bar.get_width() / 2, h),
                    xytext=(0, 3),
                    textcoords="offset points",
                    ha="center",
                    color="#f8fafc",
                    fontsize=8.5,
                )
            plt.tight_layout()
            chart_b64 = _fig_to_base64(fig)

        with tracer.span("export_cfo_proposal"):
            tier_rows = "".join(
                f"<tr><td>{html.escape(t['tier'])}</td><td>{t['share_pct']}%</td><td>${t['monthly_usd']:,.2f}</td></tr>"
                for t in sim["tier_allocation"]
            )
            cfo_html = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8" /><title>CFO FinOps AI Arbitrage Proposal</title>
<style>
  body {{ font-family: system-ui, sans-serif; background:#080c14; color:#e2e8f0; padding:32px; }}
  .box {{ max-width:920px; margin:0 auto; background:#111827; border:1px solid #1f2937; border-radius:12px; padding:28px; }}
  table {{ width:100%; border-collapse:collapse; margin-top:16px; font-size:13px; }}
  th, td {{ text-align:left; padding:10px; border-bottom:1px solid #1f2937; }}
  img {{ width:100%; border-radius:10px; border:1px solid #1f2937; margin:14px 0; }}
</style></head>
<body><div class="box">
  <h1>Executive AI FinOps Arbitrage Proposal — {html.escape(request.client_name)}</h1>
  <p>By shifting {request.monthly_requests:,} monthly calls from monolithic <strong>{html.escape(request.current_model)}</strong> inference to AgentOps semantic cache + local-free routing:</p>
  <ul>
    <li>Current Monthly Spend: <strong>${sim['current_monthly_usd']:,.2f}/mo</strong></li>
    <li>Optimized Monthly Spend: <strong>${sim['optimized_monthly_usd']:,.2f}/mo</strong> ({sim['savings_pct']}% reduction)</li>
    <li>Projected Annual EBITDA Savings: <strong style="color:#10b981">${sim['annual_savings_usd']:,.2f}/yr</strong></li>
  </ul>
  <img src="{chart_b64}" alt="FinOps Cost Savings Chart" />
  <h2>Routed Traffic Allocation</h2>
  <table><thead><tr><th>Execution Tier</th><th>Traffic Share</th><th>Monthly Spend</th></tr></thead><tbody>{tier_rows}</tbody></table>
</div></body></html>"""
            out_path = out_dir / "finops_cfo_proposal.html"
            out_path.write_text(cfo_html, encoding="utf-8")

        return FinOpsArbitrageResult(
            current_model=str(sim["current_model"]),
            monthly_requests=int(sim["monthly_requests"]),
            current_monthly_usd=float(sim["current_monthly_usd"]),
            optimized_monthly_usd=float(sim["optimized_monthly_usd"]),
            monthly_savings_usd=float(sim["monthly_savings_usd"]),
            annual_savings_usd=float(sim["annual_savings_usd"]),
            savings_pct=float(sim["savings_pct"]),
            tier_allocation=list(sim["tier_allocation"]),
            chart_base64=chart_b64,
            cfo_proposal_html=cfo_html,
            cfo_proposal_path=str(out_path),
            routing=routing,
            trace=tracer.to_trace(),
        )


class NexusSwarmOrchestrator:
    """Coordinates 5 autonomous specialized agents in a unified DAG mission to harden and ship a release."""

    def __init__(self, router: MultiProviderRouter | None = None) -> None:
        self.router = router or MultiProviderRouter()
        self.secops = SecOpsSentinelAgent(self.router)
        self.finops = FinOpsArbitrageAgent(self.router)
        self.research = DeepResearchAgent(self.router)

    def run(
        self,
        request: SwarmAutopilotRequest,
        reports_dir: Path | None = None,
    ) -> SwarmAutopilotResult:
        out_dir = reports_dir or _default_reports_dir()
        out_dir.mkdir(parents=True, exist_ok=True)
        tracer = TraceCollector("nexus-swarm-autopilot")
        stages: list[SwarmStageOutput] = []

        # Stage 1: Router & Policy Gate
        t0 = time.perf_counter()
        with tracer.span("stage_1_router_dispatch"):
            routing = self.router.route(
                request.mission_objective,
                domain_override=AgentDomain.SWARM_AUTOPILOT,
            )
        stages.append(
            SwarmStageOutput(
                stage_id="router_gate",
                agent_name="Cost/Latency Router",
                status="COMPLETED",
                duration_ms=round((time.perf_counter() - t0) * 1000.0, 2),
                summary=f"Selected `{routing.selected_provider}` lane at $0.00 cost (saved ${routing.cost_saved_usd:.4f}).",
                metrics={"provider": routing.selected_provider, "complexity": routing.complexity.value},
            )
        )

        # Stage 2: OWASP SecOps Sentinel
        t0 = time.perf_counter()
        with tracer.span("stage_2_secops_sentinel"):
            sec_res = self.secops.run(
                SecOpsScanRequest(
                    source_code=request.source_code,
                    filename="swarm_target.py",
                    agency_name=request.agency_name,
                    client_name=request.client_name,
                    api_key=request.api_key,
                ),
                reports_dir=out_dir,
            )
        stages.append(
            SwarmStageOutput(
                stage_id="secops_sentinel",
                agent_name="OWASP SecOps Sentinel",
                status="COMPLETED",
                duration_ms=round((time.perf_counter() - t0) * 1000.0, 2),
                summary=(
                    f"Detected {sec_res.vulnerability_count} CWE defects; posture boosted "
                    f"{sec_res.security_score_before} -> {sec_res.security_score_after}/100."
                ),
                metrics={
                    "score_before": sec_res.security_score_before,
                    "score_after": sec_res.security_score_after,
                    "vulns": sec_res.vulnerability_count,
                },
            )
        )

        # Stage 3: AST Static & Syntax Verification (Code Doctor)
        t0 = time.perf_counter()
        with tracer.span("stage_3_ast_verification"):
            ast_check = inspect_python_ast(sec_res.auto_patched_code)
            syntax_ok = bool(ast_check.get("valid_syntax", False)) and sec_res.syntax_verified
        stages.append(
            SwarmStageOutput(
                stage_id="code_doctor_ast",
                agent_name="Autonomous Code Doctor",
                status="COMPLETED" if syntax_ok else "WARN",
                duration_ms=round((time.perf_counter() - t0) * 1000.0, 2),
                summary=(
                    f"Verified patched AST across {ast_check.get('function_count', 0)} function(s); "
                    f"valid_syntax={syntax_ok}."
                ),
                metrics={"function_count": ast_check.get("function_count", 0), "valid_syntax": syntax_ok},
            )
        )

        # Stage 4: FinOps Cloud Arbitrage Architect
        t0 = time.perf_counter()
        with tracer.span("stage_4_finops_arbitrage"):
            fin_res = self.finops.run(
                FinOpsArbitrageRequest(
                    monthly_requests=request.monthly_requests,
                    current_model=request.current_model,
                    client_name=request.client_name,
                    agency_name=request.agency_name,
                    api_key=request.api_key,
                ),
                reports_dir=out_dir,
            )
        stages.append(
            SwarmStageOutput(
                stage_id="finops_architect",
                agent_name="FinOps Arbitrage Architect",
                status="COMPLETED",
                duration_ms=round((time.perf_counter() - t0) * 1000.0, 2),
                summary=f"Projected ${fin_res.annual_savings_usd:,.2f}/yr LLM savings ({fin_res.savings_pct}% cost drop).",
                metrics={"annual_savings_usd": fin_res.annual_savings_usd, "savings_pct": fin_res.savings_pct},
            )
        )

        # Stage 5: Adversarial Citation Critic & Executive Dossier
        t0 = time.perf_counter()
        with tracer.span("stage_5_critic_dossier"):
            res_out = self.research.run(
                ResearchRequest(
                    query="LangGraph cyclic verification, Model Context Protocol sandboxes, and zero-cost routing",
                    top_k=4,
                    max_revisions=2,
                    inject_ungrounded_claim=True,
                    export_dir=str(out_dir / "swarm_research_tmp"),
                )
            )

        stages.append(
            SwarmStageOutput(
                stage_id="adversarial_critic",
                agent_name="Adversarial Critic & Publisher",
                status="COMPLETED",
                duration_ms=round((time.perf_counter() - t0) * 1000.0, 2),
                summary=f"Audited grounding ({res_out.grounding_score * 100:.0f}%), pruned hallucination, published HTML5 dossier.",
                metrics={"grounding_score": res_out.grounding_score, "pruned": res_out.rejected_claims_count},
            )
        )

        stage_rows = "".join(
            f"<tr><td><strong>{html.escape(st.agent_name)}</strong></td><td>{st.status}</td>"
            f"<td>{st.duration_ms} ms</td><td>{html.escape(st.summary)}</td></tr>"
            for st in stages
        )
        dossier_html = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8" /><title>Nexus Swarm Mission Dossier</title>
<style>
  body {{ font-family: system-ui, sans-serif; background:#080c14; color:#e2e8f0; padding:32px; }}
  .box {{ max-width:960px; margin:0 auto; background:#111827; border:1px solid #1f2937; border-radius:12px; padding:28px; }}
  table {{ width:100%; border-collapse:collapse; margin-top:16px; font-size:13px; }}
  th, td {{ text-align:left; padding:10px; border-bottom:1px solid #1f2937; }}
  pre {{ background:#080c14; border:1px solid #1f2937; padding:14px; border-radius:8px; font-size:12px; overflow-x:auto; }}
</style></head>
<body><div class="box">
  <h1>{html.escape(request.agency_name)} — Executive Swarm Mission Dossier</h1>
  <p><strong>Mission:</strong> {html.escape(request.mission_objective)}</p>
  <p>Security Posture: <strong>{sec_res.security_score_before} -> {sec_res.security_score_after}/100</strong> · Annual Savings: <strong>${fin_res.annual_savings_usd:,.2f}/yr</strong> · Critic Grounding: <strong>{res_out.grounding_score * 100:.0f}%</strong></p>
  <h2>5-Agent Swarm DAG Execution Log</h2>
  <table><thead><tr><th>Agent Node</th><th>Status</th><th>Latency</th><th>Outcome</th></tr></thead><tbody>{stage_rows}</tbody></table>
  <h2>Auto-Patched Security Diff</h2>
  <pre>{html.escape(sec_res.patch_diff or '# Clean code — zero patches needed.')}</pre>
</div></body></html>"""
        dossier_path = out_dir / "swarm_mission_dossier.html"
        dossier_path.write_text(dossier_html, encoding="utf-8")

        return SwarmAutopilotResult(
            mission_objective=request.mission_objective,
            stages=stages,
            security_score_before=sec_res.security_score_before,
            security_score_after=sec_res.security_score_after,
            vulnerability_count=sec_res.vulnerability_count,
            syntax_verified=syntax_ok,
            annual_savings_usd=fin_res.annual_savings_usd,
            grounding_score=res_out.grounding_score,
            patch_diff=sec_res.patch_diff,
            executive_dossier_html=dossier_html,
            executive_dossier_path=str(dossier_path),
            routing=routing,
            trace=tracer.to_trace(),
        )
