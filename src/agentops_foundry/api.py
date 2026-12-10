"""FastAPI service exposing AgentOps Cloud Commercial SaaS UI, Billing, MCP tools, and domain agents."""

from __future__ import annotations

import json
import os
import shutil
import subprocess
from pathlib import Path
from typing import Any

from fastapi import BackgroundTasks, FastAPI, HTTPException
from fastapi.responses import HTMLResponse

from agentops_foundry.agents.code_fix import CodeFixAgent
from agentops_foundry.agents.data_analyst import DataAnalystAgent
from agentops_foundry.agents.deep_research import DeepResearchAgent
from agentops_foundry.agents.enterprise import (
    ContractRedlineAgent,
    FinOpsArbitrageAgent,
    NexusSwarmOrchestrator,
    SecOpsSentinelAgent,
    SREIncidentAgent,
)
from agentops_foundry.billing import SaaSBillingEngine
from agentops_foundry.mcp_hub.server import (
    get_registered_tools_metadata,
    invoke_registered_tool,
    mcp,
)
from agentops_foundry.models import (
    CheckoutRequest,
    CodeFixRequest,
    CodeFixResult,
    ContractRedlineRequest,
    ContractRedlineResult,
    CustomCitationAuditRequest,
    CustomCodeDoctorRequest,
    CustomCSVReportRequest,
    CustomCSVReportResult,
    DataAnalysisRequest,
    DataAnalysisResult,
    FinOpsArbitrageRequest,
    FinOpsArbitrageResult,
    MCPToolInvokeRequest,
    ResearchReportResult,
    ResearchRequest,
    RouteRequest,
    RoutingDecision,
    SecOpsScanRequest,
    SecOpsScanResult,
    SREIncidentRequest,
    SREIncidentResult,
    SwarmAutopilotRequest,
    SwarmAutopilotResult,
    TenantAccount,
    WebhookUpgradeRequest,
)
from agentops_foundry.router.gateway import MultiProviderRouter
from agentops_foundry.studio import (
    generate_csv_bi_report,
    run_custom_citation_audit,
    run_custom_code_doctor,
)
from agentops_foundry.webapp import get_saas_dashboard_html


def _resolve_reports_dir() -> Path:
    if (Path.cwd() / "pyproject.toml").exists():
        reports = Path.cwd() / "reports"
    else:
        reports = Path(__file__).resolve().parents[2] / "reports"
    reports.mkdir(parents=True, exist_ok=True)
    return reports


app = FastAPI(
    title="AgentOps Sovereign OS — Commercial Multi-Agent SaaS API",
    version="0.3.0",
    description="Commercial SaaS OS with 8 Autonomous Enterprise Agents, 5-Agent Swarm Autopilot, BYOK Zero-COGS Routing, and 10-Tool FastMCP Hub.",
)

_reports_dir = _resolve_reports_dir()
_billing_engine = SaaSBillingEngine(_reports_dir / "saas_billing.db")
_router = MultiProviderRouter()
_code_fix_agent = CodeFixAgent(_router)
_research_agent = DeepResearchAgent(_router)
_data_analyst_agent = DataAnalystAgent(_router)
_secops_agent = SecOpsSentinelAgent(_router)
_contract_agent = ContractRedlineAgent(_router)
_sre_agent = SREIncidentAgent(_router)
_finops_agent = FinOpsArbitrageAgent(_router)
_swarm_orchestrator = NexusSwarmOrchestrator(_router)
_metrics_store: dict[str, Any] = {
    "total_requests": 0,
    "total_cost_usd": 0.0,
    "total_commercial_saved_usd": 0.0,
    "by_domain": {
        "CODE_FIX": 0,
        "DEEP_RESEARCH": 0,
        "DATA_ANALYST": 0,
        "SECOPS_SENTINEL": 0,
        "CONTRACT_REDLINE": 0,
        "SRE_INCIDENT": 0,
        "FINOPS_ARBITRAGE": 0,
        "SWARM_AUTOPILOT": 0,
    },
}


def _record_metrics(decision: RoutingDecision) -> None:
    _metrics_store["total_requests"] += 1
    _metrics_store["total_commercial_saved_usd"] = round(
        _metrics_store["total_commercial_saved_usd"] + decision.cost_saved_usd,
        5,
    )
    dom = decision.domain.value
    _metrics_store["by_domain"][dom] = _metrics_store["by_domain"].get(dom, 0) + 1


def _authorize_and_charge(api_key: str, feature: str, byok_provider: str | None = None) -> TenantAccount:
    try:
        return _billing_engine.consume_credit(api_key, feature=feature, byok_provider=byok_provider)
    except PermissionError as exc:
        raise HTTPException(status_code=401, detail=str(exc)) from exc
    except RuntimeError as exc:
        if "QUOTA_EXCEEDED" in str(exc):
            raise HTTPException(
                status_code=402,
                detail="Monthly credit quota exhausted. Upgrade to Pro ($49/mo) or Agency ($149/mo) via /billing/checkout.",
            ) from exc
        raise


@app.get("/", response_class=HTMLResponse)
def dashboard() -> HTMLResponse:
    return HTMLResponse(content=get_saas_dashboard_html())


@app.get("/health")
def health() -> dict[str, str]:
    return {
        "status": "ok",
        "service": "agentops-cloud",
        "mode": "zero-key-local",
        "billing": "enabled",
    }


@app.get("/billing/status")
def billing_status() -> dict[str, Any]:
    return _billing_engine.get_revenue_summary()


@app.post("/billing/checkout")
def billing_checkout(request: CheckoutRequest) -> dict[str, Any]:
    return _billing_engine.create_checkout_session(request)


@app.post("/billing/webhook", response_model=TenantAccount)
def billing_webhook(request: WebhookUpgradeRequest) -> TenantAccount:
    try:
        return _billing_engine.process_webhook_upgrade(
            tenant_id=request.tenant_id,
            target_tier=request.target_tier,
            payment_provider=request.payment_provider,
            event_id=request.event_id,
        )
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


DRIVE_REPORTS_FOLDER_ID = "1ZekWDo7WlphQaQRzVZL07QeHn1-Wl-HJ"


def _sync_file_to_drive(file_path_str: str) -> None:
    """Upload or update generated studio reports inside Google Drive without blocking HTTP responses."""
    if os.environ.get("PYTEST_CURRENT_TEST") or not shutil.which("gdrive"):
        return
    fpath = Path(file_path_str)
    if not fpath.exists():
        return
    try:
        ls_proc = subprocess.run(
            ["gdrive", "readonly", "ls", DRIVE_REPORTS_FOLDER_ID, "--max", "100", "--json"],
            capture_output=True,
            text=True,
            timeout=15,
        )
        existing: dict[str, str] = {}
        if ls_proc.returncode == 0 and ls_proc.stdout.strip():
            items = json.loads(ls_proc.stdout)
            if isinstance(items, list):
                existing = {
                    str(item["name"]): str(item["id"])
                    for item in items
                    if isinstance(item, dict) and "name" in item and "id" in item
                }
        if fpath.name in existing:
            cmd = ["gdrive", "mutate", "update", existing[fpath.name], str(fpath)]
        else:
            cmd = ["gdrive", "mutate", "upload", str(fpath), "--parent", DRIVE_REPORTS_FOLDER_ID]
        subprocess.run(cmd, capture_output=True, text=True, timeout=25)
    except Exception:
        pass


@app.post("/studio/csv-report", response_model=CustomCSVReportResult)
def studio_csv_report(
    request: CustomCSVReportRequest,
    background_tasks: BackgroundTasks,
) -> CustomCSVReportResult:
    tenant = _authorize_and_charge(request.api_key, "csv_bi_report", request.byok_provider)
    result = generate_csv_bi_report(request, tenant=tenant, reports_dir=_reports_dir)
    background_tasks.add_task(_sync_file_to_drive, result.html_report_path)
    return result


@app.post("/studio/citation-audit")
def studio_citation_audit(
    request: CustomCitationAuditRequest,
    background_tasks: BackgroundTasks,
) -> dict[str, Any]:
    tenant = _authorize_and_charge(request.api_key, "citation_audit", request.byok_provider)
    result = run_custom_citation_audit(request, tenant=tenant, reports_dir=_reports_dir)
    if result.get("certificate_path"):
        background_tasks.add_task(_sync_file_to_drive, str(result["certificate_path"]))
    return result


@app.post("/studio/code-doctor", response_model=CodeFixResult)
def studio_code_doctor(request: CustomCodeDoctorRequest) -> CodeFixResult:
    _authorize_and_charge(request.api_key, "code_doctor", request.byok_provider)
    result = run_custom_code_doctor(request)
    _record_metrics(result.routing)
    return result


@app.post("/studio/secops-audit", response_model=SecOpsScanResult)
def studio_secops_audit(
    request: SecOpsScanRequest,
    background_tasks: BackgroundTasks,
) -> SecOpsScanResult:
    tenant = _authorize_and_charge(request.api_key, "secops_audit", request.byok_provider)
    result = _secops_agent.run(request, reports_dir=_reports_dir)
    result.tenant = tenant
    _record_metrics(result.routing)
    background_tasks.add_task(_sync_file_to_drive, result.soc2_certificate_path)
    return result


@app.post("/studio/contract-redline", response_model=ContractRedlineResult)
def studio_contract_redline(
    request: ContractRedlineRequest,
    background_tasks: BackgroundTasks,
) -> ContractRedlineResult:
    tenant = _authorize_and_charge(request.api_key, "contract_redline", request.byok_provider)
    result = _contract_agent.run(request, reports_dir=_reports_dir)
    result.tenant = tenant
    _record_metrics(result.routing)
    background_tasks.add_task(_sync_file_to_drive, result.html_dossier_path)
    return result


@app.post("/studio/sre-incident", response_model=SREIncidentResult)
def studio_sre_incident(
    request: SREIncidentRequest,
    background_tasks: BackgroundTasks,
) -> SREIncidentResult:
    tenant = _authorize_and_charge(request.api_key, "sre_incident", request.byok_provider)
    result = _sre_agent.run(request, reports_dir=_reports_dir)
    result.tenant = tenant
    _record_metrics(result.routing)
    background_tasks.add_task(_sync_file_to_drive, result.postmortem_html_path)
    return result


@app.post("/studio/finops-arbitrage", response_model=FinOpsArbitrageResult)
def studio_finops_arbitrage(
    request: FinOpsArbitrageRequest,
    background_tasks: BackgroundTasks,
) -> FinOpsArbitrageResult:
    tenant = _authorize_and_charge(request.api_key, "finops_arbitrage", request.byok_provider)
    result = _finops_agent.run(request, reports_dir=_reports_dir)
    result.tenant = tenant
    _record_metrics(result.routing)
    background_tasks.add_task(_sync_file_to_drive, result.cfo_proposal_path)
    return result


@app.post("/studio/swarm-autopilot", response_model=SwarmAutopilotResult)
def studio_swarm_autopilot(
    request: SwarmAutopilotRequest,
    background_tasks: BackgroundTasks,
) -> SwarmAutopilotResult:
    tenant = _authorize_and_charge(request.api_key, "swarm_autopilot", request.byok_provider)
    result = _swarm_orchestrator.run(request, reports_dir=_reports_dir)
    result.tenant = tenant
    _record_metrics(result.routing)
    background_tasks.add_task(_sync_file_to_drive, result.executive_dossier_path)
    return result


@app.post("/route", response_model=RoutingDecision)
def route_task(request: RouteRequest) -> RoutingDecision:
    decision = _router.route(
        request.prompt,
        simulate_primary_failure=request.simulate_primary_failure,
        prefer_ollama=request.prefer_ollama,
    )
    _record_metrics(decision)
    return decision


@app.post("/agents/code-fix", response_model=CodeFixResult)
def run_code_fix(request: CodeFixRequest) -> CodeFixResult:
    result = _code_fix_agent.run(request)
    _record_metrics(result.routing)
    return result


@app.post("/agents/research", response_model=ResearchReportResult)
def run_research(request: ResearchRequest) -> ResearchReportResult:
    result = _research_agent.run(request)
    _record_metrics(result.routing)
    return result


@app.post("/agents/data-analyst", response_model=DataAnalysisResult)
def run_data_analyst(request: DataAnalysisRequest) -> DataAnalysisResult:
    result = _data_analyst_agent.run(request)
    _record_metrics(result.routing)
    return result


@app.get("/mcp/tools")
async def list_mcp_tools() -> dict[str, Any]:
    tools = await mcp.list_tools()
    if not tools:
        meta = get_registered_tools_metadata()
    else:
        meta = [
            {"name": t.name, "description": (t.description or "").strip()}
            for t in tools
        ]
    return {"server": mcp.name, "tool_count": len(meta), "tools": meta}


@app.post("/mcp/invoke")
def invoke_mcp_tool(request: MCPToolInvokeRequest) -> dict[str, Any]:
    try:
        output = invoke_registered_tool(request.tool_name, request.arguments)
        return {"tool_name": request.tool_name, "status": "ok", "result": output}
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"{type(exc).__name__}: {exc}") from exc


@app.get("/metrics")
def get_metrics() -> dict[str, Any]:
    return dict(_metrics_store)
