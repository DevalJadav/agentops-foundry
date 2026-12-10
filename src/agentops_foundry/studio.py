"""Commercial studio workflows: White-Label CSV-to-BI, Custom Citation Audit, and Custom Code Doctor."""

from __future__ import annotations

import base64
import html
import io
import re
import sqlite3
import tempfile
from pathlib import Path
from typing import Any

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

from agentops_foundry.agents.code_fix import CodeFixAgent
from agentops_foundry.agents.deep_research import DeepResearchAgent
from agentops_foundry.mcp_hub.server import execute_sqlite_query, inspect_sqlite_schema
from agentops_foundry.models import (
    CodeFixRequest,
    CodeFixResult,
    CustomCitationAuditRequest,
    CustomCodeDoctorRequest,
    CustomCSVReportRequest,
    CustomCSVReportResult,
    QueryAttempt,
    ResearchRequest,
    TenantAccount,
)


def _sanitize_col(name: str, idx: int) -> str:
    cleaned = re.sub(r"[^a-z0-9_]+", "_", str(name).strip().lower()).strip("_")
    return cleaned or f"col_{idx}"


def _safe_hex_color(color: str) -> str:
    return color if re.fullmatch(r"#[0-9a-fA-F]{6}", color.strip()) else "#0ea5e9"


def generate_csv_bi_report(
    request: CustomCSVReportRequest,
    tenant: TenantAccount,
    reports_dir: Path,
) -> CustomCSVReportResult:
    """Ingest arbitrary CSV text into SQLite, run self-healing SQL + Matplotlib, and output white-label BI HTML."""
    df = pd.read_csv(io.StringIO(request.csv_content))
    if df.empty:
        raise ValueError("Uploaded CSV contains no data rows.")

    df.columns = [_sanitize_col(c, i) for i, c in enumerate(df.columns)]
    numeric_cols = df.select_dtypes(include="number").columns.tolist()
    cat_cols = [c for c in df.columns if c not in numeric_cols]
    group_col = cat_cols[0] if cat_cols else df.columns[0]
    metric_col = numeric_cols[0] if numeric_cols else df.columns[-1]

    # Pick columns referenced in question if present
    q_lower = request.question.lower()
    for c in cat_cols:
        if c.replace("_", " ") in q_lower or c in q_lower:
            group_col = c
            break
    for c in numeric_cols:
        if c.replace("_", " ") in q_lower or c in q_lower:
            metric_col = c
            break

    brand_hex = _safe_hex_color(request.brand_color)
    white_label = tenant.white_label_enabled
    header_brand = request.agency_name if white_label else "AgentOps Cloud (Upgrade to Agency for White-Label)"

    reports_dir.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="agentops_csv_") as tmp_dir:
        db_path = Path(tmp_dir) / "custom_bi.db"
        conn = sqlite3.connect(db_path)
        try:
            df.to_sql("custom_data", conn, if_exists="replace", index=False)
        finally:
            conn.close()

        schema_info = inspect_sqlite_schema(str(db_path))
        valid_cols = [c["name"] for c in schema_info["tables"]["custom_data"]["columns"]]

        agg_expr = (
            f"ROUND(SUM({metric_col}), 2) AS total_{metric_col}, "
            f"ROUND(AVG({metric_col}), 2) AS avg_{metric_col}, "
            "COUNT(*) AS record_count"
            if metric_col in numeric_cols
            else "COUNT(*) AS record_count"
        )
        healed_target_sql = (
            f"SELECT {group_col}, {agg_expr} "
            f"FROM custom_data GROUP BY {group_col} ORDER BY 2 DESC LIMIT 12"
        )

        attempts: list[QueryAttempt] = []
        current_sql = (
            f"SELECT segment_group, {agg_expr} "
            f"FROM custom_data GROUP BY segment_group ORDER BY 2 DESC LIMIT 12"
            if request.simulate_initial_schema_error and "segment_group" not in valid_cols
            else healed_target_sql
        )

        final_exec: dict[str, Any] = {}
        for attempt_num in range(1, 4):
            res = execute_sqlite_query(str(db_path), current_sql)
            if res["succeeded"]:
                attempts.append(
                    QueryAttempt(
                        attempt=attempt_num,
                        sql=current_sql,
                        succeeded=True,
                        error=None,
                        repair_note=None,
                        row_count=res["row_count"],
                    )
                )
                final_exec = res
                break

            err_msg = res["error"] or "SQL error"
            repaired_sql = re.sub(r"\bsegment_group\b", group_col, current_sql)
            attempts.append(
                QueryAttempt(
                    attempt=attempt_num,
                    sql=current_sql,
                    succeeded=False,
                    error=err_msg,
                    repair_note=f"Self-healed missing alias `segment_group` -> verified schema column `{group_col}`.",
                    row_count=0,
                )
            )
            current_sql = repaired_sql
        else:
            raise RuntimeError(f"SQL execution failed after retries: {final_exec.get('error')}")

        rows = final_exec["rows"]
        res_df = pd.DataFrame(rows)
        plot_col = res_df.columns[1] if len(res_df.columns) > 1 else res_df.columns[0]

        chart_png = Path(tmp_dir) / "bi_chart.png"
        fig, ax = plt.subplots(figsize=(7.2, 3.8), dpi=130)
        fig.patch.set_facecolor("#0f172a")
        ax.set_facecolor("#1e293b")
        x_labels = res_df[group_col].astype(str).tolist()
        y_vals = pd.to_numeric(res_df[plot_col], errors="coerce").fillna(0.0).tolist()
        bars = ax.bar(x_labels, y_vals, color=brand_hex, edgecolor="#f8fafc", linewidth=0.5, width=0.55)
        ax.set_title(f"{request.client_name}: {request.question[:54]}", color="#f8fafc", fontsize=11, pad=10)
        ax.set_xlabel(group_col, color="#cbd5e1", fontsize=9)
        ax.set_ylabel(plot_col, color="#cbd5e1", fontsize=9)
        ax.tick_params(colors="#cbd5e1", labelsize=8)
        ax.grid(axis="y", linestyle="--", alpha=0.25, color="#94a3b8")
        for bar in bars:
            h = bar.get_height()
            ax.annotate(
                f"{h:,.1f}",
                xy=(bar.get_x() + bar.get_width() / 2, h),
                xytext=(0, 3),
                textcoords="offset points",
                ha="center",
                va="bottom",
                color="#f8fafc",
                fontsize=8,
            )
        plt.tight_layout()
        fig.savefig(chart_png)
        plt.close(fig)

        chart_b64 = "data:image/png;base64," + base64.b64encode(chart_png.read_bytes()).decode("ascii")

    healed_from_error = any(not a.succeeded for a in attempts)
    stats_summary: dict[str, Any] = {
        "input_rows": int(len(df)),
        "grouped_rows": int(len(rows)),
        "group_column": group_col,
        "metric_column": metric_col,
        "total_metric": round(float(pd.to_numeric(df[metric_col], errors="coerce").sum()), 2)
        if metric_col in numeric_cols
        else int(len(df)),
        "mean_metric": round(float(pd.to_numeric(df[metric_col], errors="coerce").mean()), 2)
        if metric_col in numeric_cols
        else int(len(df)),
    }

    table_headers = "".join(f"<th>{html.escape(c)}</th>" for c in final_exec["columns"])
    table_rows_html = "".join(
        "<tr>" + "".join(f"<td>{html.escape(str(row[c]))}</td>" for c in final_exec["columns"]) + "</tr>"
        for row in rows
    )
    audit_items_html = "".join(
        f"<li><strong>Attempt {a.attempt} ({'OK' if a.succeeded else 'HEALED'}):</strong> "
        f"<code>{html.escape(a.sql)}</code>"
        + (f"<br/><span style='color:#f59e0b'>{html.escape(a.repair_note or '')}</span>" if a.repair_note else "")
        + "</li>"
        for a in attempts
    )

    html_report = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<title>{html.escape(header_brand)} — Executive BI Report for {html.escape(request.client_name)}</title>
<style>
  body {{ font-family: system-ui, -apple-system, sans-serif; background: #0b1120; color: #e2e8f0; margin: 0; padding: 32px; }}
  .container {{ max-width: 920px; margin: 0 auto; background: #111827; border: 1px solid #1e293b; border-radius: 14px; padding: 28px; }}
  .badge {{ display: inline-block; background: {brand_hex}; color: #fff; font-size: 12px; font-weight: 700; padding: 4px 10px; border-radius: 999px; }}
  .kpis {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 14px; margin: 20px 0; }}
  .kpi {{ background: #0f172a; border: 1px solid #1e293b; border-radius: 10px; padding: 14px; }}
  .kpi-val {{ font-size: 22px; font-weight: 700; color: {brand_hex}; }}
  .kpi-lbl {{ font-size: 12px; color: #94a3b8; margin-top: 4px; }}
  table {{ width: 100%; border-collapse: collapse; margin-top: 16px; font-size: 13px; }}
  th, td {{ text-align: left; padding: 10px; border-bottom: 1px solid #1e293b; }}
  th {{ color: #94a3b8; }}
  img {{ width: 100%; border-radius: 10px; border: 1px solid #1e293b; margin-top: 14px; }}
  code {{ font-family: ui-monospace, monospace; font-size: 12px; color: #38bdf8; }}
</style>
</head>
<body>
  <div class="container">
    <span class="badge">{html.escape(header_brand)}</span>
    <h1 style="margin: 12px 0 4px;">Executive BI Report: {html.escape(request.client_name)}</h1>
    <p style="color:#94a3b8;margin-top:0;">Question: {html.escape(request.question)}</p>
    <div class="kpis">
      <div class="kpi"><div class="kpi-val">{stats_summary['input_rows']}</div><div class="kpi-lbl">Source Rows Analyzed</div></div>
      <div class="kpi"><div class="kpi-val">{stats_summary['total_metric']:,}</div><div class="kpi-lbl">Total ({html.escape(metric_col)})</div></div>
      <div class="kpi"><div class="kpi-val">{stats_summary['mean_metric']:,}</div><div class="kpi-lbl">Mean ({html.escape(metric_col)})</div></div>
    </div>
    <h2>Visualization</h2>
    <img src="{chart_b64}" alt="Executive Chart" />
    <h2>Aggregated Breakdown</h2>
    <table><thead><tr>{table_headers}</tr></thead><tbody>{table_rows_html}</tbody></table>
    <h2>Self-Healing SQL Audit Trail</h2>
    <ul>{audit_items_html}</ul>
  </div>
</body>
</html>
"""
    out_html_path = reports_dir / "whitelabel_bi_report.html"
    out_html_path.write_text(html_report, encoding="utf-8")

    return CustomCSVReportResult(
        question=request.question,
        agency_name=header_brand,
        client_name=request.client_name,
        white_label_applied=white_label,
        table_name="custom_data",
        healed_sql=current_sql,
        attempts_taken=len(attempts),
        healed_from_error=healed_from_error,
        attempt_history=attempts,
        columns=final_exec["columns"],
        result_rows=rows,
        statistical_summary=stats_summary,
        chart_base64=chart_b64,
        html_report=html_report,
        html_report_path=str(out_html_path),
        tenant=tenant,
        byok_active=bool(request.byok_provider and request.byok_api_key),
        owner_cost_usd=0.0,
    )


def run_custom_code_doctor(request: CustomCodeDoctorRequest) -> CodeFixResult:
    """Run CodeFixAgent over custom user-supplied Python source & pytest assertions."""
    with tempfile.TemporaryDirectory(prefix="agentops_custom_fix_") as tmp_dir:
        workdir = Path(tmp_dir)
        module_path = workdir / request.module_name
        test_path = workdir / f"test_{request.module_name}"
        module_path.write_text(request.buggy_code, encoding="utf-8")
        test_path.write_text(request.test_code, encoding="utf-8")

        return CodeFixAgent().run(
            CodeFixRequest(
                target_file=str(module_path),
                workdir=str(workdir),
                bug_description=request.bug_description,
                max_iterations=request.max_iterations,
            )
        )


def run_custom_citation_audit(
    request: CustomCitationAuditRequest,
    tenant: TenantAccount,
    reports_dir: Path,
) -> dict[str, Any]:
    """Run DeepResearchAgent over optional custom markdown documents and emit a Grounding Certificate."""
    reports_dir.mkdir(parents=True, exist_ok=True)
    brand_hex = _safe_hex_color(request.brand_color)
    header_brand = (
        request.agency_name
        if tenant.white_label_enabled
        else "AgentOps Cloud (Upgrade to Agency for White-Label)"
    )

    with tempfile.TemporaryDirectory(prefix="agentops_custom_audit_") as tmp_dir:
        tmp_path = Path(tmp_dir)
        for idx, doc in enumerate(request.custom_docs, start=1):
            title = re.sub(r"[^a-zA-Z0-9_-]+", "_", doc.get("title", f"source_{idx}")).strip("_") or f"source_{idx}"
            (tmp_path / f"{idx:02d}_{title}.md").write_text(
                doc.get("content", ""),
                encoding="utf-8",
            )

        res = DeepResearchAgent().run(
            ResearchRequest(
                query=request.query,
                top_k=5,
                max_revisions=2,
                inject_ungrounded_claim=request.inject_ungrounded_claim,
                export_dir=str(tmp_path),
            )
        )

    rows_html = "".join(
        "<tr>"
        f"<td>{html.escape(v.claim)}</td>"
        f"<td>{html.escape(', '.join(v.cited_doc_ids) or 'None')}</td>"
        f"<td style='color:{'#10b981' if v.supported else '#ef4444'}'>{'VERIFIED' if v.supported else 'PRUNED'}</td>"
        f"<td>{v.overlap_score:.2f}</td>"
        "</tr>"
        for v in res.claim_verifications
    )
    cert_html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<title>{html.escape(header_brand)} — Citation Audit Certificate</title>
<style>
  body {{ font-family: system-ui, sans-serif; background: #0b1120; color: #e2e8f0; margin: 0; padding: 32px; }}
  .card {{ max-width: 900px; margin: 0 auto; background: #111827; border: 1px solid #1e293b; border-radius: 14px; padding: 28px; }}
  .badge {{ display: inline-block; background: {brand_hex}; color: #fff; font-size: 12px; font-weight: 700; padding: 4px 10px; border-radius: 999px; }}
  table {{ width: 100%; border-collapse: collapse; margin-top: 16px; font-size: 13px; }}
  th, td {{ text-align: left; padding: 10px; border-bottom: 1px solid #1e293b; vertical-align: top; }}
  th {{ color: #94a3b8; }}
</style>
</head>
<body>
  <div class="card">
    <span class="badge">{html.escape(header_brand)}</span>
    <h1 style="margin: 12px 0 4px;">Citation &amp; Hallucination Grounding Certificate</h1>
    <p style="color:#94a3b8;">Client: {html.escape(request.client_name)} | Grounding Score: <strong>{res.grounding_score:.0%}</strong> | Ungrounded Claims Pruned: <strong>{res.rejected_claims_count}</strong></p>
    <table><thead><tr><th>Claim Statement</th><th>Citations</th><th>Status</th><th>Overlap</th></tr></thead><tbody>{rows_html}</tbody></table>
  </div>
</body>
</html>
"""
    cert_path = reports_dir / "citation_audit_certificate.html"
    cert_path.write_text(cert_html, encoding="utf-8")

    return {
        "result": res.model_dump(),
        "certificate_html": cert_html,
        "certificate_path": str(cert_path),
        "white_label_applied": tenant.white_label_enabled,
        "agency_name": header_brand,
        "tenant": tenant.model_dump(),
        "byok_active": bool(request.byok_provider and request.byok_api_key),
        "owner_cost_usd": 0.0,
    }
