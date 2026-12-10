"""Rich CLI entry point for AgentOps Foundry (`agentops demo`, `agentops eval`, `agentops mcp-info`, `agentops sync-drive`)."""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
import tempfile
from pathlib import Path

from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from agentops_foundry.agents.code_fix import CodeFixAgent
from agentops_foundry.agents.data_analyst import DataAnalystAgent, create_sample_analytics_db
from agentops_foundry.agents.deep_research import DeepResearchAgent
from agentops_foundry.mcp_hub.server import get_registered_tools_metadata
from agentops_foundry.models import (
    CodeFixRequest,
    DataAnalysisRequest,
    ResearchRequest,
)
from agentops_foundry.router.gateway import MultiProviderRouter

DEFAULT_DRIVE_FOLDER_ID = "1VTFc7iwQID5ca-R8IoYob2GoSEMnsSKP"
ARTIFACT_FILENAMES = (
    "benchmark_report.md",
    "eval_results.json",
    "research_briefing.md",
    "research_briefing.html",
    "telemetry_chart.png",
)
console = Console()


def _find_repo_reports_dir() -> Path:
    if (Path.cwd() / "pyproject.toml").exists():
        reports = Path.cwd() / "reports"
    else:
        repo_root = Path(__file__).resolve().parents[2]
        reports = repo_root / "reports"
    reports.mkdir(parents=True, exist_ok=True)
    return reports


def _list_drive_items_by_name(folder_id: str) -> dict[str, str]:
    proc = subprocess.run(
        ["gdrive", "readonly", "ls", folder_id, "--max", "100", "--json"],
        capture_output=True,
        text=True,
        timeout=20,
    )
    if proc.returncode != 0 or not proc.stdout.strip():
        return {}
    try:
        items = json.loads(proc.stdout)
    except json.JSONDecodeError:
        return {}
    if not isinstance(items, list):
        return {}
    return {
        str(item["name"]): str(item["id"])
        for item in items
        if isinstance(item, dict) and "name" in item and "id" in item
    }


def _upload_artifacts_to_drive(reports_dir: Path, folder_id: str) -> int:
    existing = _list_drive_items_by_name(folder_id)
    uploaded_count = 0
    for fname in ARTIFACT_FILENAMES:
        fpath = reports_dir / fname
        if not fpath.exists():
            continue
        if fname in existing:
            cmd = ["gdrive", "mutate", "update", existing[fname], str(fpath)]
            verb = "Updated"
        else:
            cmd = ["gdrive", "mutate", "upload", str(fpath), "--parent", folder_id]
            verb = "Uploaded"
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
        if proc.returncode == 0:
            uploaded_count += 1
            console.print(f"[cyan]{verb}[/cyan] {fname} -> Google Drive ({folder_id})")
        else:
            console.print(f"[yellow]Upload skipped for {fname}:[/yellow] {proc.stderr.strip()}")
    return uploaded_count


def cmd_demo(reports_dir: Path) -> int:
    console.print(
        Panel.fit(
            "[bold cyan]AgentOps Foundry[/bold cyan] — Zero-Key 4-in-1 Agentic AI Platform Demo",
            border_style="cyan",
        )
    )
    router = MultiProviderRouter()

    # 1. Router & MCP Hub
    decision = router.route(
        "Diagnose pytest failures and verify self-healing patch",
        simulate_primary_failure=True,
    )
    tools = get_registered_tools_metadata()
    console.print(
        Panel(
            f"[bold]Domain:[/bold] {decision.domain.value} | [bold]Complexity:[/bold] {decision.complexity.value}\n"
            f"[bold]Provider:[/bold] {decision.selected_provider} (fallback_triggered={decision.fallback_triggered})\n"
            f"[bold]API Cost:[/bold] ${decision.cost_usd:.2f} (saved ~${decision.cost_saved_usd:.4f})\n"
            f"[bold]Registered FastMCP Tools:[/bold] {len(tools)} ({', '.join(t['name'] for t in tools)})",
            title="[4] Multi-Provider Router & FastMCP Hub",
            border_style="magenta",
        )
    )

    # 2. Code-Fix Agent
    code_res = CodeFixAgent(router).run(CodeFixRequest(scenario_id="discount_calculator", max_iterations=3))
    console.print(
        Panel(
            f"[bold]Passed:[/bold] {code_res.passed} | [bold]Iterations:[/bold] {code_res.iterations_taken} | "
            f"[bold]Latency:[/bold] {code_res.trace.total_duration_ms:.1f} ms\n"
            f"[bold]Root Cause:[/bold] {code_res.root_cause_summary}\n\n"
            f"[dim]{code_res.patch_diff.strip()}[/dim]",
            title="[1] Autonomous CI / Code-Fix Agent",
            border_style="green",
        )
    )

    # 3. Deep Research + Adversarial Critic
    research_res = DeepResearchAgent(router).run(
        ResearchRequest(
            query="LangGraph cyclic agents, FastMCP tool hubs, and citation grounding",
            inject_ungrounded_claim=True,
            export_dir=str(reports_dir),
        )
    )
    console.print(
        Panel(
            f"[bold]Sub-Queries:[/bold] {len(research_res.sub_queries)} | "
            f"[bold]Revisions:[/bold] {research_res.revisions_taken} | "
            f"[bold]Pruned Ungrounded Claims:[/bold] {research_res.rejected_claims_count}\n"
            f"[bold]Grounding Score:[/bold] {research_res.grounding_score:.2%} | "
            f"[bold]Markdown:[/bold] {research_res.exported_md_path}\n"
            f"[bold]Pandoc HTML:[/bold] {research_res.exported_html_path}",
            title="[2] Deep Research & Adversarial Critic Pipeline",
            border_style="blue",
        )
    )

    # 4. Self-Healing Data Analyst Agent
    db_path = create_sample_analytics_db(reports_dir / "telemetry.db")
    chart_path = reports_dir / "telemetry_chart.png"
    analyst_res = DataAnalystAgent(router).run(
        DataAnalysisRequest(
            question="Compare average agent latency and total tokens by team",
            db_path=str(db_path),
            simulate_initial_schema_error=True,
            chart_output_path=str(chart_path),
        )
    )
    console.print(
        Panel(
            f"[bold]Attempts:[/bold] {analyst_res.attempts_taken} | "
            f"[bold]Self-Healed from SQL Error:[/bold] {analyst_res.healed_from_error}\n"
            f"[bold]Final SQL:[/bold] {analyst_res.healed_sql}\n"
            f"[bold]Rows Returned:[/bold] {len(analyst_res.result_rows)} | "
            f"[bold]Chart PNG:[/bold] {analyst_res.chart_path}",
            title="[3] Self-Healing Data Analyst & SQL/Pandas Agent",
            border_style="yellow",
        )
    )
    return 0


def cmd_eval(reports_dir: Path) -> int:
    # Support both editable installs and standard wheel installs run from repo root
    for candidate in (Path.cwd(), Path(__file__).resolve().parents[2]):
        if (candidate / "evals" / "run_evals.py").exists() and str(candidate) not in sys.path:
            sys.path.insert(0, str(candidate))
            break
    from evals.run_evals import run_benchmark_suite

    summary = run_benchmark_suite(output_dir=reports_dir)
    table = Table(title="AgentOps Foundry Quantitative Benchmark (15 Cases)")
    table.add_column("Subsystem", style="cyan")
    table.add_column("Passed", justify="right")
    table.add_column("Total", justify="right")
    table.add_column("Pass Rate", justify="right", style="green")
    table.add_column("Avg Latency (ms)", justify="right")
    table.add_column("API Cost", justify="right")

    for name, stats in summary["subsystem_summary"].items():
        table.add_row(
            name,
            str(stats["passed"]),
            str(stats["total"]),
            f"{stats['pass_rate_pct']}%",
            f"{stats['avg_latency_ms']}",
            "$0.00",
        )

    console.print(table)
    console.print(
        f"[bold green]Overall:[/bold green] {summary['passed_cases']}/{summary['total_cases']} "
        f"({summary['pass_rate_pct']}%) | Avg latency: {summary['avg_latency_ms']} ms | "
        f"Report: {summary['markdown_path']}"
    )
    return 0 if summary["passed_cases"] == summary["total_cases"] else 1


def cmd_mcp_info() -> int:
    tools = get_registered_tools_metadata()
    table = Table(title="FastMCP Registered Tools (agentops-foundry-hub)")
    table.add_column("Tool Name", style="cyan")
    table.add_column("Description")
    for tool in tools:
        table.add_row(tool["name"], tool["description"])
    console.print(table)
    return 0


def cmd_sync_drive(reports_dir: Path, folder_id: str, upload: bool) -> int:
    proc = subprocess.run(
        ["gdrive", "readonly", "ls", folder_id, "--max", "20"],
        capture_output=True,
        text=True,
        timeout=15,
    )
    if proc.returncode != 0:
        console.print(f"[red]Drive check failed:[/red] {proc.stderr.strip()}")
        return 1

    console.print(f"[green]Connected to Google Drive folder {folder_id}[/green]")
    if proc.stdout.strip():
        console.print(proc.stdout.strip())
    else:
        console.print("[dim]Folder currently has 0 items.[/dim]")

    if upload:
        _upload_artifacts_to_drive(reports_dir, folder_id)
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="agentops",
        description="AgentOps Foundry CLI — Zero-Key Multi-Agent Portfolio Platform",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    demo_p = sub.add_parser("demo", help="Run all 4 agent subsystems end-to-end")
    demo_p.add_argument(
        "--drive-only",
        action="store_true",
        help="Run in an ephemeral temp dir, upload outputs to Google Drive, and leave 0 local files",
    )
    demo_p.add_argument("--folder-id", default=DEFAULT_DRIVE_FOLDER_ID)

    eval_p = sub.add_parser("eval", help="Run the 15-case benchmark evaluation suite")
    eval_p.add_argument(
        "--drive-only",
        action="store_true",
        help="Run in an ephemeral temp dir, upload reports to Google Drive, and leave 0 local files",
    )
    eval_p.add_argument("--folder-id", default=DEFAULT_DRIVE_FOLDER_ID)

    sub.add_parser("mcp-info", help="List registered FastMCP tools")

    drive_p = sub.add_parser("sync-drive", help="Check or upload generated reports to Agentic AI Drive folder")
    drive_p.add_argument("--folder-id", default=DEFAULT_DRIVE_FOLDER_ID)
    drive_p.add_argument("--upload", action="store_true", help="Upload generated reports/charts to Drive")

    args = parser.parse_args(argv)

    if args.command in ("demo", "eval") and args.drive_only:
        with tempfile.TemporaryDirectory(prefix="agentops_drive_only_") as tmp_dir:
            tmp_reports = Path(tmp_dir)
            rc = cmd_demo(tmp_reports) if args.command == "demo" else cmd_eval(tmp_reports)
            _upload_artifacts_to_drive(tmp_reports, args.folder_id)
        console.print("[green]Drive-only cleanup complete: local temporary files removed.[/green]")
        return rc

    reports_dir = _find_repo_reports_dir()
    if args.command == "demo":
        return cmd_demo(reports_dir)
    if args.command == "eval":
        return cmd_eval(reports_dir)
    if args.command == "mcp-info":
        return cmd_mcp_info()
    if args.command == "sync-drive":
        return cmd_sync_drive(reports_dir, args.folder_id, args.upload)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
