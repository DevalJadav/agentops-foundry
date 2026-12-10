"""Zero-cost multi-provider complexity router with automatic fallback."""

from __future__ import annotations

import os
import re
from typing import ClassVar

import httpx

from agentops_foundry.models import (
    AgentDomain,
    RoutingDecision,
    TaskComplexity,
)


class MultiProviderRouter:
    """Classifies tasks by domain and complexity and routes across zero-cost providers."""

    CODE_KEYWORDS: ClassVar[set[str]] = {
        "bug",
        "fix",
        "pytest",
        "test",
        "traceback",
        "ast",
        "patch",
        "diff",
        "pr",
        "refactor",
        "lint",
        "ruff",
        "exception",
        "division",
        "limiter",
        "backoff",
        "function",
        "python",
        "code",
    }
    DATA_KEYWORDS: ClassVar[set[str]] = {
        "sql",
        "sqlite",
        "pandas",
        "dataframe",
        "csv",
        "chart",
        "plot",
        "average",
        "avg",
        "sum",
        "count",
        "latency",
        "metrics",
        "telemetry",
        "incidents",
        "deployments",
        "group",
        "aggregate",
        "query",
        "database",
        "table",
    }
    RESEARCH_KEYWORDS: ClassVar[set[str]] = {
        "research",
        "report",
        "briefing",
        "cite",
        "citation",
        "verify",
        "critic",
        "compare",
        "architecture",
        "survey",
        "summarize",
        "literature",
        "grounding",
        "fact-check",
        "analysis",
        "paper",
        "whitepaper",
    }
    SECOPS_KEYWORDS: ClassVar[set[str]] = {
        "owasp",
        "cwe",
        "vulnerability",
        "vulnerabilities",
        "secops",
        "injection",
        "hardcoded",
        "secret",
        "cvss",
        "soc2",
        "security",
    }
    CONTRACT_KEYWORDS: ClassVar[set[str]] = {
        "contract",
        "msa",
        "redline",
        "indemnify",
        "indemnification",
        "liability",
        "renewal",
        "clause",
        "legal",
        "agreement",
    }
    SRE_KEYWORDS: ClassVar[set[str]] = {
        "oomkilled",
        "connectionpoolexhausted",
        "deadlockdetected",
        "kubectl",
        "postmortem",
        "sre",
        "mttr",
        "outage",
        "cascade",
    }
    FINOPS_KEYWORDS: ClassVar[set[str]] = {
        "finops",
        "arbitrage",
        "roi",
        "spend",
        "gpt-4o",
        "cfo",
        "savings",
        "budget",
    }
    SWARM_KEYWORDS: ClassVar[set[str]] = {
        "swarm",
        "autopilot",
        "orchestrator",
        "dossier",
    }
    HIGH_COMPLEXITY_HINTS: ClassVar[set[str]] = {
        "multi-agent",
        "self-healing",
        "verify",
        "critic",
        "adversarial",
        "root cause",
        "root-cause",
        "patch",
        "pr",
        "pipeline",
        "synthesize",
        "benchmark",
        "cross-table",
        "join",
        "traceback",
        "chart",
        "regression",
        "owasp",
        "redline",
        "postmortem",
        "arbitrage",
        "swarm",
    }

    # Comparable commercial blended price per 1K tokens for savings reporting
    COMMERCIAL_USD_PER_1K_TOKENS: ClassVar[float] = 0.006

    def classify_domain(self, prompt: str) -> AgentDomain:
        tokens = set(re.findall(r"[a-z0-9_-]+", prompt.lower()))
        scores = {
            AgentDomain.CODE_FIX: len(tokens & self.CODE_KEYWORDS),
            AgentDomain.DATA_ANALYST: len(tokens & self.DATA_KEYWORDS),
            AgentDomain.DEEP_RESEARCH: len(tokens & self.RESEARCH_KEYWORDS),
            AgentDomain.SECOPS_SENTINEL: len(tokens & self.SECOPS_KEYWORDS),
            AgentDomain.CONTRACT_REDLINE: len(tokens & self.CONTRACT_KEYWORDS),
            AgentDomain.SRE_INCIDENT: len(tokens & self.SRE_KEYWORDS),
            AgentDomain.FINOPS_ARBITRAGE: len(tokens & self.FINOPS_KEYWORDS),
            AgentDomain.SWARM_AUTOPILOT: len(tokens & self.SWARM_KEYWORDS),
        }
        best_domain = max(scores, key=lambda d: scores[d])
        if scores[best_domain] == 0:
            return AgentDomain.DEEP_RESEARCH
        return best_domain

    def classify_complexity(self, prompt: str, domain: AgentDomain) -> TaskComplexity:
        lower = prompt.lower()
        words = re.findall(r"\S+", lower)
        hit_count = sum(1 for hint in self.HIGH_COMPLEXITY_HINTS if hint in lower)

        if hit_count >= 2 or len(words) >= 18:
            return TaskComplexity.HIGH
        if hit_count == 1 or len(words) >= 9 or domain in {AgentDomain.CODE_FIX, AgentDomain.DATA_ANALYST}:
            return TaskComplexity.MEDIUM
        return TaskComplexity.LOW

    def _ollama_is_available(self) -> bool:
        ollama_host = os.environ.get("OLLAMA_HOST", "").strip()
        if not ollama_host:
            return False
        try:
            resp = httpx.get(f"{ollama_host.rstrip('/')}/api/tags", timeout=0.6)
            return resp.status_code == 200
        except httpx.HTTPError:
            return False

    def route(
        self,
        prompt: str,
        *,
        domain_override: AgentDomain | None = None,
        simulate_primary_failure: bool = False,
        prefer_ollama: bool = False,
    ) -> RoutingDecision:
        domain = domain_override or self.classify_domain(prompt)
        complexity = self.classify_complexity(prompt, domain)

        base_tokens = max(250, len(prompt.split()) * 42)
        multiplier = {
            TaskComplexity.LOW: 1.0,
            TaskComplexity.MEDIUM: 1.8,
            TaskComplexity.HIGH: 2.8,
        }[complexity]
        estimated_tokens = int(base_tokens * multiplier)
        commercial_cost = round((estimated_tokens / 1000.0) * self.COMMERCIAL_USD_PER_1K_TOKENS, 5)

        if complexity == TaskComplexity.LOW:
            fallback_chain = ["local-free-fast", "local-free-reasoning"]
        elif prefer_ollama and self._ollama_is_available():
            fallback_chain = ["ollama-local", "local-free-reasoning", "local-free-fast"]
        else:
            fallback_chain = ["local-free-reasoning", "local-free-fast"]

        fallback_triggered = False
        if simulate_primary_failure and len(fallback_chain) > 1:
            selected_provider = fallback_chain[1]
            fallback_triggered = True
            rationale = (
                f"Classified as {domain.value} ({complexity.value} complexity). "
                f"Primary tier '{fallback_chain[0]}' experienced a simulated transient error; "
                f"automatically fell back to '{selected_provider}' at $0.00 cost."
            )
        else:
            selected_provider = fallback_chain[0]
            rationale = (
                f"Classified as {domain.value} ({complexity.value} complexity). "
                f"Routed to zero-key tier '{selected_provider}', saving ${commercial_cost:.4f} vs commercial APIs."
            )

        return RoutingDecision(
            prompt=prompt,
            domain=domain,
            complexity=complexity,
            selected_provider=selected_provider,
            estimated_tokens=estimated_tokens,
            cost_usd=0.0,
            estimated_commercial_cost_usd=commercial_cost,
            cost_saved_usd=commercial_cost,
            fallback_chain=fallback_chain,
            fallback_triggered=fallback_triggered,
            rationale=rationale,
        )
