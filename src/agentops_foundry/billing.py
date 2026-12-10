"""Commercial SaaS billing, multi-tenant credit metering, and webhook engine."""

from __future__ import annotations

import sqlite3
import threading
import uuid
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from agentops_foundry.models import (
    CheckoutRequest,
    SubscriptionTier,
    TenantAccount,
)

TIER_CATALOG: dict[SubscriptionTier, dict[str, Any]] = {
    SubscriptionTier.FREE: {
        "monthly_price_usd": 0.0,
        "monthly_credits": 5,
        "white_label_enabled": False,
        "features": [
            "5 Monthly Agent Credits",
            "Built-in Demo Scenarios",
            "Standard AgentOps Branding",
        ],
    },
    SubscriptionTier.PRO: {
        "monthly_price_usd": 49.0,
        "monthly_credits": 250,
        "white_label_enabled": False,
        "features": [
            "250 Monthly Agent Credits",
            "Custom CSV, Document & Python Upload",
            "Bring-Your-Own-Key (BYOK) LLM Toggle",
        ],
    },
    SubscriptionTier.AGENCY: {
        "monthly_price_usd": 149.0,
        "monthly_credits": 2000,
        "white_label_enabled": True,
        "features": [
            "2,000 Monthly Agent Credits",
            "White-Label Branded Client Reports (HTML5)",
            "Custom Agency Logo/Color & Unlimited BYOK",
        ],
    },
}


class SaaSBillingEngine:
    """SQLite-backed multi-tenant subscription, credit metering, and Stripe/LemonSqueezy engine."""

    def __init__(self, db_path: str | Path) -> None:
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._lock = threading.Lock()
        self._init_db()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path, check_same_thread=False)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_db(self) -> None:
        with self._lock:
            conn = self._connect()
            try:
                conn.executescript(
                    """
                    CREATE TABLE IF NOT EXISTS tenants (
                        tenant_id TEXT PRIMARY KEY,
                        name TEXT NOT NULL,
                        api_key TEXT UNIQUE NOT NULL,
                        tier TEXT NOT NULL,
                        monthly_price_usd REAL NOT NULL,
                        credits_remaining INTEGER NOT NULL,
                        credits_used INTEGER NOT NULL DEFAULT 0,
                        white_label_enabled INTEGER NOT NULL DEFAULT 0,
                        byok_provider TEXT
                    );

                    CREATE TABLE IF NOT EXISTS billing_events (
                        event_id TEXT PRIMARY KEY,
                        tenant_id TEXT NOT NULL,
                        event_type TEXT NOT NULL,
                        details TEXT NOT NULL,
                        created_at TEXT NOT NULL
                    );
                    """
                )
                count = int(conn.execute("SELECT COUNT(*) FROM tenants").fetchone()[0])
                if count == 0:
                    seed_tenants = [
                        (
                            "tenant-free",
                            "Starter Trial Workspace",
                            "sk_free_demo_01",
                            SubscriptionTier.FREE.value,
                            0.0,
                            5,
                            0,
                            0,
                            None,
                        ),
                        (
                            "tenant-pro",
                            "Growth Indie Builder",
                            "sk_pro_demo_02",
                            SubscriptionTier.PRO.value,
                            49.0,
                            250,
                            0,
                            0,
                            None,
                        ),
                        (
                            "tenant-agency",
                            "Apex AI Consulting Agency",
                            "sk_agency_demo_03",
                            SubscriptionTier.AGENCY.value,
                            149.0,
                            2000,
                            0,
                            1,
                            "byok-ready",
                        ),
                    ]
                    conn.executemany(
                        """
                        INSERT INTO tenants (
                            tenant_id, name, api_key, tier, monthly_price_usd,
                            credits_remaining, credits_used, white_label_enabled, byok_provider
                        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                        """,
                        seed_tenants,
                    )
                conn.commit()
            finally:
                conn.close()

    @staticmethod
    def _row_to_tenant(row: sqlite3.Row) -> TenantAccount:
        return TenantAccount(
            tenant_id=row["tenant_id"],
            name=row["name"],
            api_key=row["api_key"],
            tier=SubscriptionTier(row["tier"]),
            monthly_price_usd=float(row["monthly_price_usd"]),
            credits_remaining=int(row["credits_remaining"]),
            credits_used=int(row["credits_used"]),
            white_label_enabled=bool(row["white_label_enabled"]),
            byok_provider=row["byok_provider"],
            owner_cost_usd=0.0,
        )

    def list_tenants(self) -> list[TenantAccount]:
        with self._lock:
            conn = self._connect()
            try:
                rows = conn.execute(
                    "SELECT * FROM tenants ORDER BY monthly_price_usd ASC, tenant_id ASC"
                ).fetchall()
                return [self._row_to_tenant(r) for r in rows]
            finally:
                conn.close()

    def get_tenant_by_key(self, api_key: str) -> TenantAccount | None:
        with self._lock:
            conn = self._connect()
            try:
                row = conn.execute(
                    "SELECT * FROM tenants WHERE api_key = ?",
                    (api_key,),
                ).fetchone()
                return self._row_to_tenant(row) if row else None
            finally:
                conn.close()

    def consume_credit(
        self,
        api_key: str,
        feature: str,
        byok_provider: str | None = None,
    ) -> TenantAccount:
        with self._lock:
            conn = self._connect()
            try:
                row = conn.execute(
                    "SELECT * FROM tenants WHERE api_key = ?",
                    (api_key,),
                ).fetchone()
                if not row:
                    raise PermissionError("Invalid tenant API key.")
                if int(row["credits_remaining"]) <= 0:
                    raise RuntimeError("QUOTA_EXCEEDED")

                next_byok = byok_provider if byok_provider else row["byok_provider"]
                conn.execute(
                    """
                    UPDATE tenants
                    SET credits_remaining = credits_remaining - 1,
                        credits_used = credits_used + 1,
                        byok_provider = ?
                    WHERE tenant_id = ?
                    """,
                    (next_byok, row["tenant_id"]),
                )
                conn.execute(
                    """
                    INSERT INTO billing_events (event_id, tenant_id, event_type, details, created_at)
                    VALUES (?, ?, ?, ?, ?)
                    """,
                    (
                        f"use_{uuid.uuid4().hex[:10]}",
                        row["tenant_id"],
                        "credit_consumed",
                        f"feature={feature}; byok={bool(byok_provider)}",
                        datetime.now(UTC).isoformat(),
                    ),
                )
                conn.commit()
                updated = conn.execute(
                    "SELECT * FROM tenants WHERE tenant_id = ?",
                    (row["tenant_id"],),
                ).fetchone()
                return self._row_to_tenant(updated)
            finally:
                conn.close()

    def create_checkout_session(self, req: CheckoutRequest) -> dict[str, Any]:
        plan = TIER_CATALOG[req.target_tier]
        session_id = f"cs_{req.payment_provider}_{uuid.uuid4().hex[:10]}"
        checkout_url = (
            f"https://checkout.stripe.com/c/pay/{session_id}"
            if req.payment_provider == "stripe"
            else f"https://app.lemonsqueezy.com/checkout/buy/{session_id}"
        )
        return {
            "session_id": session_id,
            "payment_provider": req.payment_provider,
            "tenant_id": req.tenant_id,
            "target_tier": req.target_tier.value,
            "monthly_price_usd": plan["monthly_price_usd"],
            "credits_included": plan["monthly_credits"],
            "checkout_url": checkout_url,
            "webhook_endpoint": "/billing/webhook",
        }

    def process_webhook_upgrade(
        self,
        tenant_id: str,
        target_tier: SubscriptionTier,
        payment_provider: str = "stripe",
        event_id: str | None = None,
    ) -> TenantAccount:
        plan = TIER_CATALOG[target_tier]
        with self._lock:
            conn = self._connect()
            try:
                row = conn.execute(
                    "SELECT * FROM tenants WHERE tenant_id = ?",
                    (tenant_id,),
                ).fetchone()
                if not row:
                    raise KeyError(f"Unknown tenant_id: {tenant_id}")

                new_credits = max(int(row["credits_remaining"]), int(plan["monthly_credits"]))
                if target_tier != SubscriptionTier(row["tier"]):
                    new_credits = int(row["credits_remaining"]) + int(plan["monthly_credits"])

                conn.execute(
                    """
                    UPDATE tenants
                    SET tier = ?,
                        monthly_price_usd = ?,
                        credits_remaining = ?,
                        white_label_enabled = ?
                    WHERE tenant_id = ?
                    """,
                    (
                        target_tier.value,
                        float(plan["monthly_price_usd"]),
                        new_credits,
                        1 if plan["white_label_enabled"] else 0,
                        tenant_id,
                    ),
                )
                conn.execute(
                    """
                    INSERT OR REPLACE INTO billing_events (event_id, tenant_id, event_type, details, created_at)
                    VALUES (?, ?, ?, ?, ?)
                    """,
                    (
                        event_id or f"wh_{uuid.uuid4().hex[:10]}",
                        tenant_id,
                        f"{payment_provider}.subscription.upgraded",
                        f"tier={target_tier.value}; price=${plan['monthly_price_usd']}",
                        datetime.now(UTC).isoformat(),
                    ),
                )
                conn.commit()
                updated = conn.execute(
                    "SELECT * FROM tenants WHERE tenant_id = ?",
                    (tenant_id,),
                ).fetchone()
                return self._row_to_tenant(updated)
            finally:
                conn.close()

    def set_credits_for_test(self, tenant_id: str, credits_remaining: int) -> TenantAccount:
        with self._lock:
            conn = self._connect()
            try:
                conn.execute(
                    "UPDATE tenants SET credits_remaining = ? WHERE tenant_id = ?",
                    (credits_remaining, tenant_id),
                )
                conn.commit()
                row = conn.execute(
                    "SELECT * FROM tenants WHERE tenant_id = ?",
                    (tenant_id,),
                ).fetchone()
                if not row:
                    raise KeyError(f"Unknown tenant_id: {tenant_id}")
                return self._row_to_tenant(row)
            finally:
                conn.close()

    def get_revenue_summary(self) -> dict[str, Any]:
        tenants = self.list_tenants()
        active_mrr = round(sum(t.monthly_price_usd for t in tenants), 2)
        total_credits_used = sum(t.credits_used for t in tenants)
        paid_tenants = sum(1 for t in tenants if t.monthly_price_usd > 0)
        return {
            "active_mrr_usd": active_mrr,
            "annualized_arr_usd": round(active_mrr * 12.0, 2),
            "paid_tenants": paid_tenants,
            "total_tenants": len(tenants),
            "total_credits_consumed": total_credits_used,
            "owner_api_cost_usd": 0.0,
            "gross_margin_pct": 100.0,
            "plans": {tier.value: cfg for tier, cfg in TIER_CATALOG.items()},
            "tenants": [t.model_dump() for t in tenants],
        }
