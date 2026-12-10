"""Strict Pydantic v2 schemas for routing, observability, and domain agents."""

from __future__ import annotations

from datetime import UTC, datetime
from enum import StrEnum
from typing import Any

from pydantic import BaseModel, Field


class TaskComplexity(StrEnum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"


class AgentDomain(StrEnum):
    CODE_FIX = "CODE_FIX"
    DEEP_RESEARCH = "DEEP_RESEARCH"
    DATA_ANALYST = "DATA_ANALYST"
    SECOPS_SENTINEL = "SECOPS_SENTINEL"
    CONTRACT_REDLINE = "CONTRACT_REDLINE"
    SRE_INCIDENT = "SRE_INCIDENT"
    FINOPS_ARBITRAGE = "FINOPS_ARBITRAGE"
    SWARM_AUTOPILOT = "SWARM_AUTOPILOT"


class RoutingDecision(BaseModel):
    prompt: str
    domain: AgentDomain
    complexity: TaskComplexity
    selected_provider: str = Field(
        description="Selected free/local provider tier (e.g., local-free-fast, local-free-reasoning, ollama-local)"
    )
    estimated_tokens: int = Field(ge=0)
    cost_usd: float = Field(default=0.0, ge=0.0)
    estimated_commercial_cost_usd: float = Field(default=0.0, ge=0.0)
    cost_saved_usd: float = Field(default=0.0, ge=0.0)
    fallback_chain: list[str] = Field(default_factory=list)
    fallback_triggered: bool = False
    rationale: str


class TraceSpan(BaseModel):
    name: str
    duration_ms: float = Field(ge=0.0)
    status: str = "ok"
    metadata: dict[str, Any] = Field(default_factory=dict)
    started_at: str = Field(default_factory=lambda: datetime.now(UTC).isoformat())


class ExecutionTrace(BaseModel):
    trace_id: str
    agent_name: str
    spans: list[TraceSpan] = Field(default_factory=list)
    total_duration_ms: float = Field(default=0.0, ge=0.0)
    total_cost_usd: float = Field(default=0.0, ge=0.0)


class RouteRequest(BaseModel):
    prompt: str = Field(min_length=1)
    simulate_primary_failure: bool = False
    prefer_ollama: bool = False


class CodeFixRequest(BaseModel):
    target_file: str | None = None
    workdir: str | None = None
    bug_description: str = "Diagnose failing pytest assertions and apply an AST-safe patch."
    scenario_id: str | None = None
    max_iterations: int = Field(default=3, ge=1, le=10)


class CodeFixResult(BaseModel):
    target_file: str
    workdir: str
    bug_description: str
    passed: bool
    iterations_taken: int = Field(ge=0)
    initial_pytest_output: str
    final_pytest_output: str
    patch_diff: str
    root_cause_summary: str
    pr_markdown_body: str
    routing: RoutingDecision
    trace: ExecutionTrace


class Citation(BaseModel):
    doc_id: str
    title: str
    source: str
    relevance_score: float = Field(ge=0.0)
    excerpt: str


class ClaimVerification(BaseModel):
    claim: str
    cited_doc_ids: list[str] = Field(default_factory=list)
    supported: bool
    overlap_score: float = Field(ge=0.0, le=1.0)
    reason: str


class ResearchRequest(BaseModel):
    query: str = Field(min_length=3)
    top_k: int = Field(default=4, ge=1, le=10)
    max_revisions: int = Field(default=2, ge=1, le=5)
    inject_ungrounded_claim: bool = False
    export_dir: str | None = None
    include_drive_docs: bool = True


class ResearchReportResult(BaseModel):
    query: str
    sub_queries: list[str]
    verified_citations: list[Citation]
    claim_verifications: list[ClaimVerification]
    rejected_claims_count: int = Field(ge=0)
    revisions_taken: int = Field(ge=1)
    grounding_score: float = Field(ge=0.0, le=1.0)
    markdown_report: str
    exported_md_path: str | None = None
    exported_html_path: str | None = None
    routing: RoutingDecision
    trace: ExecutionTrace


class QueryAttempt(BaseModel):
    attempt: int = Field(ge=1)
    sql: str
    succeeded: bool
    error: str | None = None
    repair_note: str | None = None
    row_count: int = Field(default=0, ge=0)


class DataAnalysisRequest(BaseModel):
    question: str = Field(min_length=3)
    db_path: str | None = None
    max_retries: int = Field(default=3, ge=1, le=6)
    simulate_initial_schema_error: bool = True
    chart_output_path: str | None = None


class DataAnalysisResult(BaseModel):
    question: str
    db_path: str
    healed_sql: str
    attempts_taken: int = Field(ge=1)
    healed_from_error: bool
    attempt_history: list[QueryAttempt]
    columns: list[str]
    result_rows: list[dict[str, Any]]
    statistical_summary: dict[str, Any]
    chart_path: str | None = None
    routing: RoutingDecision
    trace: ExecutionTrace


class SubscriptionTier(StrEnum):
    FREE = "FREE"
    PRO = "PRO"
    AGENCY = "AGENCY"


class TenantAccount(BaseModel):
    tenant_id: str
    name: str
    api_key: str
    tier: SubscriptionTier
    monthly_price_usd: float = Field(ge=0.0)
    credits_remaining: int = Field(ge=0)
    credits_used: int = Field(default=0, ge=0)
    white_label_enabled: bool = False
    byok_provider: str | None = None
    owner_cost_usd: float = Field(default=0.0, ge=0.0)


class CheckoutRequest(BaseModel):
    tenant_id: str = "tenant-free"
    target_tier: SubscriptionTier = SubscriptionTier.PRO
    payment_provider: str = Field(default="stripe", pattern="^(stripe|lemonsqueezy)$")


class WebhookUpgradeRequest(BaseModel):
    tenant_id: str
    target_tier: SubscriptionTier
    payment_provider: str = "stripe"
    event_id: str = "evt_live_upgrade_001"


class CustomCSVReportRequest(BaseModel):
    csv_content: str = Field(min_length=5)
    question: str = Field(default="Analyze total revenue and average order value by segment")
    agency_name: str = Field(default="AgentOps Cloud")
    client_name: str = Field(default="Acme Enterprise")
    brand_color: str = Field(default="#0ea5e9")
    api_key: str = Field(default="sk_agency_demo_03")
    byok_provider: str | None = None
    byok_api_key: str | None = None
    simulate_initial_schema_error: bool = True


class CustomCSVReportResult(BaseModel):
    question: str
    agency_name: str
    client_name: str
    white_label_applied: bool
    table_name: str
    healed_sql: str
    attempts_taken: int = Field(ge=1)
    healed_from_error: bool
    attempt_history: list[QueryAttempt]
    columns: list[str]
    result_rows: list[dict[str, Any]]
    statistical_summary: dict[str, Any]
    chart_base64: str
    html_report: str
    html_report_path: str
    tenant: TenantAccount
    byok_active: bool = False
    owner_cost_usd: float = 0.0


class CustomCodeDoctorRequest(BaseModel):
    buggy_code: str = Field(min_length=10)
    test_code: str = Field(min_length=10)
    module_name: str = Field(default="custom_module.py", pattern=r"^[a-zA-Z_][a-zA-Z0-9_]*\.py$")
    bug_description: str = "Diagnose and heal failing assertions in custom Python module."
    max_iterations: int = Field(default=3, ge=1, le=5)
    api_key: str = Field(default="sk_pro_demo_02")
    byok_provider: str | None = None
    byok_api_key: str | None = None


class CustomCitationAuditRequest(BaseModel):
    query: str = Field(min_length=3)
    custom_docs: list[dict[str, str]] = Field(default_factory=list)
    inject_ungrounded_claim: bool = True
    agency_name: str = Field(default="AgentOps Cloud")
    client_name: str = Field(default="Compliance Review")
    brand_color: str = Field(default="#10b981")
    api_key: str = Field(default="sk_pro_demo_02")
    byok_provider: str | None = None
    byok_api_key: str | None = None


class SecurityFinding(BaseModel):
    rule_id: str
    cwe_id: str
    severity: str
    cvss_score: float = Field(ge=0.0, le=10.0)
    line: int = Field(ge=1)
    snippet: str
    remediation: str


class SecOpsScanRequest(BaseModel):
    source_code: str = Field(min_length=5)
    filename: str = "service_app.py"
    agency_name: str = "AgentOps Sovereign OS"
    client_name: str = "Enterprise Security Review"
    brand_color: str = "#06b6d4"
    api_key: str = "sk_agency_demo_03"
    byok_provider: str | None = None
    byok_api_key: str | None = None


class SecOpsScanResult(BaseModel):
    filename: str
    security_score_before: int = Field(ge=0, le=100)
    security_score_after: int = Field(ge=0, le=100)
    vulnerability_count: int = Field(ge=0)
    findings: list[SecurityFinding]
    auto_patched_code: str
    patch_diff: str
    syntax_verified: bool
    soc2_certificate_html: str
    soc2_certificate_path: str
    routing: RoutingDecision
    trace: ExecutionTrace
    tenant: TenantAccount | None = None


class ContractClauseFlag(BaseModel):
    category: str
    severity: str
    risk_weight: int = Field(ge=0)
    original_excerpt: str
    redline_replacement: str
    negotiation_leverage: str


class ContractRedlineRequest(BaseModel):
    contract_text: str = Field(min_length=15)
    counterparty_name: str = "Apex Vendor Corp"
    agency_name: str = "AgentOps LegalOps"
    brand_color: str = "#10b981"
    api_key: str = "sk_agency_demo_03"
    byok_provider: str | None = None
    byok_api_key: str | None = None


class ContractRedlineResult(BaseModel):
    counterparty_name: str
    overall_risk_score: int = Field(ge=0, le=100)
    risk_level: str
    flagged_count: int = Field(ge=0)
    flagged_clauses: list[ContractClauseFlag]
    redlined_contract_text: str
    html_dossier: str
    html_dossier_path: str
    routing: RoutingDecision
    trace: ExecutionTrace
    tenant: TenantAccount | None = None


class SREIncidentRequest(BaseModel):
    log_text: str = Field(min_length=10)
    service_name: str = "agentops-api-prod"
    agency_name: str = "AgentOps SRE Command"
    api_key: str = "sk_agency_demo_03"
    byok_provider: str | None = None
    byok_api_key: str | None = None


class SREIncidentResult(BaseModel):
    service_name: str
    total_log_lines: int = Field(ge=0)
    error_line_count: int = Field(ge=0)
    root_cause: str
    signature_counts: dict[str, int]
    cascade_timeline: list[str]
    anomaly_metrics: dict[str, Any]
    remediation_commands: list[str]
    chart_base64: str
    postmortem_html: str
    postmortem_html_path: str
    routing: RoutingDecision
    trace: ExecutionTrace
    tenant: TenantAccount | None = None


class FinOpsArbitrageRequest(BaseModel):
    monthly_requests: int = Field(default=250000, ge=1000)
    avg_input_tokens: int = Field(default=1800, ge=50)
    avg_output_tokens: int = Field(default=600, ge=20)
    current_model: str = "gpt-4o"
    cache_hit_ratio: float = Field(default=0.28, ge=0.05, le=0.65)
    client_name: str = "Enterprise Engineering"
    agency_name: str = "AgentOps FinOps Studio"
    api_key: str = "sk_agency_demo_03"
    byok_provider: str | None = None
    byok_api_key: str | None = None


class FinOpsArbitrageResult(BaseModel):
    current_model: str
    monthly_requests: int
    current_monthly_usd: float
    optimized_monthly_usd: float
    monthly_savings_usd: float
    annual_savings_usd: float
    savings_pct: float
    tier_allocation: list[dict[str, Any]]
    chart_base64: str
    cfo_proposal_html: str
    cfo_proposal_path: str
    routing: RoutingDecision
    trace: ExecutionTrace
    tenant: TenantAccount | None = None


class SwarmAutopilotRequest(BaseModel):
    mission_objective: str = Field(
        default="Harden release candidate: patch security holes, verify tests, optimize LLM FinOps cost, and compile boardroom dossier.",
        min_length=5,
    )
    source_code: str = (
        'API_KEY = "sk-live-secret-99887766"\n'
        "def fetch_user(cursor, user_id):\n"
        '    cursor.execute(f"SELECT * FROM users WHERE id = {user_id}")\n'
        "    return cursor.fetchall()\n"
    )
    monthly_requests: int = Field(default=250000, ge=1000)
    current_model: str = "gpt-4o"
    agency_name: str = "AgentOps Sovereign OS"
    client_name: str = "Global Launch Readiness"
    api_key: str = "sk_agency_demo_03"
    byok_provider: str | None = None
    byok_api_key: str | None = None


class SwarmStageOutput(BaseModel):
    stage_id: str
    agent_name: str
    status: str
    duration_ms: float
    summary: str
    metrics: dict[str, Any] = Field(default_factory=dict)


class SwarmAutopilotResult(BaseModel):
    mission_objective: str
    stages: list[SwarmStageOutput]
    security_score_before: int
    security_score_after: int
    vulnerability_count: int
    syntax_verified: bool
    annual_savings_usd: float
    grounding_score: float
    patch_diff: str
    executive_dossier_html: str
    executive_dossier_path: str
    routing: RoutingDecision
    trace: ExecutionTrace
    tenant: TenantAccount | None = None


class MCPToolInvokeRequest(BaseModel):
    tool_name: str
    arguments: dict[str, Any] = Field(default_factory=dict)


