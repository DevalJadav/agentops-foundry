"""Integration tests for FastAPI endpoints, SaaS billing/paywall, webhooks, and custom studio."""

from __future__ import annotations

from fastapi.testclient import TestClient

from agentops_foundry import api as api_module
from agentops_foundry.billing import SaaSBillingEngine

client = TestClient(api_module.app)


def test_health_and_mcp_tools_endpoints() -> None:
    health = client.get("/health")
    assert health.status_code == 200
    assert health.json()["mode"] == "zero-key-local"

    mcp_tools = client.get("/mcp/tools")
    assert mcp_tools.status_code == 200
    payload = mcp_tools.json()
    assert payload["tool_count"] == 6


def test_saas_dashboard_serves_html() -> None:
    resp = client.get("/")
    assert resp.status_code == 200
    assert "AgentOps Cloud" in resp.text
    assert "/studio/csv-report" in resp.text


def test_route_and_agent_endpoints(tmp_path) -> None:
    route_resp = client.post(
        "/route",
        json={"prompt": "Fix pytest bug in rate limiter", "simulate_primary_failure": True},
    )
    assert route_resp.status_code == 200
    assert route_resp.json()["fallback_triggered"] is True
    assert route_resp.json()["cost_usd"] == 0.0

    fix_resp = client.post(
        "/agents/code-fix",
        json={"scenario_id": "token_bucket", "max_iterations": 3},
    )
    assert fix_resp.status_code == 200
    assert fix_resp.json()["passed"] is True

    research_resp = client.post(
        "/agents/research",
        json={
            "query": "MCP tools and citation verification",
            "inject_ungrounded_claim": True,
            "export_dir": str(tmp_path / "res"),
        },
    )
    assert research_resp.status_code == 200
    assert research_resp.json()["grounding_score"] == 1.0

    data_resp = client.post(
        "/agents/data-analyst",
        json={
            "question": "Analyze incident MTTR by severity",
            "simulate_initial_schema_error": True,
            "chart_output_path": str(tmp_path / "chart.png"),
        },
    )
    assert data_resp.status_code == 200
    assert data_resp.json()["healed_from_error"] is True

    metrics_resp = client.get("/metrics")
    assert metrics_resp.status_code == 200
    assert metrics_resp.json()["total_requests"] >= 4
    assert metrics_resp.json()["total_cost_usd"] == 0.0


def test_commercial_billing_paywall_webhook_and_studio(tmp_path, monkeypatch) -> None:
    isolated_billing = SaaSBillingEngine(tmp_path / "test_billing.db")
    monkeypatch.setattr(api_module, "_billing_engine", isolated_billing)
    monkeypatch.setattr(api_module, "_reports_dir", tmp_path)

    # 1. Check initial SaaS revenue status
    status_resp = client.get("/billing/status")
    assert status_resp.status_code == 200
    assert status_resp.json()["active_mrr_usd"] == 198.0
    assert status_resp.json()["gross_margin_pct"] == 100.0

    # 2. Invalid API key returns 401
    bad_key_resp = client.post(
        "/studio/csv-report",
        json={"csv_content": "region,sales\nUS,100\n", "api_key": "sk_invalid"},
    )
    assert bad_key_resp.status_code == 401

    # 3. Exhaust free tenant credits -> returns HTTP 402 Payment Required
    isolated_billing.set_credits_for_test("tenant-free", 0)
    paywall_resp = client.post(
        "/studio/csv-report",
        json={"csv_content": "region,sales\nUS,100\nEU,200\n", "api_key": "sk_free_demo_01"},
    )
    assert paywall_resp.status_code == 402

    # 4. Checkout session + webhook upgrade from FREE -> AGENCY unlocks 2000 credits & white-label
    checkout_resp = client.post(
        "/billing/checkout",
        json={"tenant_id": "tenant-free", "target_tier": "AGENCY", "payment_provider": "stripe"},
    )
    assert checkout_resp.status_code == 200
    assert checkout_resp.json()["monthly_price_usd"] == 149.0

    wh_resp = client.post(
        "/billing/webhook",
        json={"tenant_id": "tenant-free", "target_tier": "AGENCY", "payment_provider": "stripe"},
    )
    assert wh_resp.status_code == 200
    upgraded = wh_resp.json()
    assert upgraded["tier"] == "AGENCY"
    assert upgraded["white_label_enabled"] is True
    assert upgraded["credits_remaining"] == 2000

    # 5. Now the upgraded tenant generates a branded white-label CSV BI report with BYOK active
    csv_payload = "region,revenue_usd\nNorth America,142500\nEurope,98400\nAPAC,76200\n"
    bi_resp = client.post(
        "/studio/csv-report",
        json={
            "csv_content": csv_payload,
            "question": "Compare revenue_usd by region",
            "agency_name": "Deval AI Studio",
            "client_name": "Global Corp",
            "api_key": "sk_free_demo_01",
            "byok_provider": "gemini",
            "byok_api_key": "customer_byok_sample",
        },
    )
    assert bi_resp.status_code == 200
    bi_data = bi_resp.json()
    assert bi_data["white_label_applied"] is True
    assert bi_data["healed_from_error"] is True
    assert bi_data["byok_active"] is True
    assert bi_data["owner_cost_usd"] == 0.0
    assert bi_data["chart_base64"].startswith("data:image/png;base64,")
    assert "Deval AI Studio" in bi_data["html_report"]
    assert "Global Corp" in bi_data["html_report"]
    assert bi_data["tenant"]["credits_remaining"] == 1999

    # 6. Custom Code Doctor heals user-pasted buggy code + pytest suite
    code_resp = client.post(
        "/studio/code-doctor",
        json={
            "buggy_code": (
                "def mean_latency(samples: list[float]) -> float:\n"
                "    return round(sum(samples) / len(samples), 2)\n"
            ),
            "test_code": (
                "from custom_module import mean_latency\n"
                "def test_empty():\n"
                "    assert mean_latency([]) == 0.0\n"
                "def test_vals():\n"
                "    assert mean_latency([10.0, 20.0]) == 15.0\n"
            ),
            "api_key": "sk_pro_demo_02",
        },
    )
    assert code_resp.status_code == 200
    assert code_resp.json()["passed"] is True

    # 7. Custom Citation Audit processes user-pasted doc & prunes hallucination
    audit_resp = client.post(
        "/studio/citation-audit",
        json={
            "query": "Bounded retries and Model Context Protocol compliance",
            "custom_docs": [
                {
                    "title": "Security Standard",
                    "content": "Bounded retries and Model Context Protocol sandboxes ensure deterministic execution.",
                }
            ],
            "inject_ungrounded_claim": True,
            "api_key": "sk_agency_demo_03",
        },
    )
    assert audit_resp.status_code == 200
    assert audit_resp.json()["result"]["grounding_score"] == 1.0
    assert audit_resp.json()["result"]["rejected_claims_count"] >= 1
