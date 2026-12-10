"""Agent #1: Autonomous CI / Code-Fix & PR Review Agent built with LangGraph."""

from __future__ import annotations

import difflib
import re
import shutil
import tempfile
from pathlib import Path
from typing import Any, TypedDict

from langgraph.graph import END, START, StateGraph

from agentops_foundry.mcp_hub.server import inspect_python_ast, run_pytest_in_sandbox
from agentops_foundry.models import AgentDomain, CodeFixRequest, CodeFixResult
from agentops_foundry.router.gateway import MultiProviderRouter
from agentops_foundry.trace import TraceCollector


class CodeFixState(TypedDict):
    target_file: str
    workdir: str
    bug_description: str
    max_iterations: int
    iteration: int
    original_source: str
    current_source: str
    ast_report: dict[str, Any]
    initial_pytest_output: str
    latest_pytest_output: str
    passed: bool
    repair_notes: list[str]
    patch_diff: str
    pr_markdown_body: str


SCENARIO_TEMPLATES: dict[str, dict[str, str]] = {
    "discount_calculator": {
        "module_name": "discount_calculator.py",
        "bug_description": "Fix ZeroDivisionError and negative/over-100 discount boundary handling in discount_calculator.py.",
        "buggy_code": (
            '"""Pricing discount utility with boundary and zero-division defects."""\n\n\n'
            "def effective_discount_pct(original_price: float, paid_price: float) -> float:\n"
            '    """Return percentage discount between original and paid prices."""\n'
            "    return round(((original_price - paid_price) / original_price) * 100.0, 2)\n\n\n"
            "def apply_discount(amount: float, discount_pct: float) -> float:\n"
            '    """Apply percentage discount to an order amount."""\n'
            "    return round(amount * (1.0 - discount_pct / 100.0), 2)\n"
        ),
        "test_code": (
            "import pytest\n"
            "from discount_calculator import apply_discount, effective_discount_pct\n\n\n"
            "def test_effective_discount_standard() -> None:\n"
            "    assert effective_discount_pct(100.0, 75.0) == 25.0\n\n\n"
            "def test_effective_discount_zero_original_price() -> None:\n"
            "    assert effective_discount_pct(0.0, 0.0) == 0.0\n\n\n"
            "def test_apply_discount_rejects_invalid_percentage() -> None:\n"
            "    with pytest.raises(ValueError):\n"
            "        apply_discount(100.0, -5.0)\n"
            "    with pytest.raises(ValueError):\n"
            "        apply_discount(100.0, 110.0)\n"
        ),
    },
    "token_bucket": {
        "module_name": "token_bucket.py",
        "bug_description": "Fix off-by-one capacity check and refill overflow in token_bucket.py.",
        "buggy_code": (
            '"""Simple token bucket rate limiter."""\n\n\n'
            "class TokenBucket:\n"
            "    def __init__(self, capacity: int, tokens: int | None = None) -> None:\n"
            "        self.capacity = capacity\n"
            "        self.tokens = capacity if tokens is None else tokens\n\n"
            "    def consume(self, amount: int) -> bool:\n"
            "        if self.tokens > amount:\n"
            "            self.tokens -= amount\n"
            "            return True\n"
            "        return False\n\n"
            "    def refill(self, amount: int) -> int:\n"
            "        self.tokens = self.tokens + amount\n"
            "        return self.tokens\n"
        ),
        "test_code": (
            "from token_bucket import TokenBucket\n\n\n"
            "def test_consume_exact_remaining_tokens() -> None:\n"
            "    bucket = TokenBucket(capacity=5, tokens=5)\n"
            "    assert bucket.consume(5) is True\n"
            "    assert bucket.tokens == 0\n\n\n"
            "def test_refill_never_exceeds_capacity() -> None:\n"
            "    bucket = TokenBucket(capacity=10, tokens=8)\n"
            "    assert bucket.refill(5) == 10\n"
        ),
    },
    "json_sanitizer": {
        "module_name": "json_sanitizer.py",
        "bug_description": "Fix Python mutable default argument leak in json_sanitizer.py.",
        "buggy_code": (
            '"""Tag accumulator utility for JSON payloads."""\n\n\n'
            "def collect_tags(new_tags: list[str], existing: list[str] = []) -> list[str]:\n"
            "    for tag in new_tags:\n"
            "        cleaned = tag.strip().lower()\n"
            "        if cleaned and cleaned not in existing:\n"
            "            existing.append(cleaned)\n"
            "    return existing\n"
        ),
        "test_code": (
            "from json_sanitizer import collect_tags\n\n\n"
            "def test_collect_tags_isolated_calls() -> None:\n"
            '    first = collect_tags(["AI", "Agent"])\n'
            '    second = collect_tags(["MCP"])\n'
            '    assert first == ["ai", "agent"]\n'
            '    assert second == ["mcp"]\n'
        ),
    },
    "retry_backoff": {
        "module_name": "retry_backoff.py",
        "bug_description": "Fix exponential backoff formula and negative delay clamp in retry_backoff.py.",
        "buggy_code": (
            '"""Exponential retry backoff calculator."""\n\n\n'
            "def compute_backoff(attempt: int, base_delay: float = 1.0, jitter: float = 0.25) -> float:\n"
            "    delay = (base_delay * attempt) - jitter\n"
            "    return round(delay, 3)\n"
        ),
        "test_code": (
            "from retry_backoff import compute_backoff\n\n\n"
            "def test_backoff_non_negative_on_attempt_zero() -> None:\n"
            "    assert compute_backoff(0, base_delay=0.1, jitter=0.5) >= 0.0\n\n\n"
            "def test_backoff_scales_exponentially() -> None:\n"
            "    d1 = compute_backoff(1, base_delay=1.0, jitter=0.0)\n"
            "    d3 = compute_backoff(3, base_delay=1.0, jitter=0.0)\n"
            "    assert d1 == 2.0\n"
            "    assert d3 == 8.0\n"
        ),
    },
    "metric_aggregator": {
        "module_name": "metric_aggregator.py",
        "bug_description": "Fix empty sequence crashes in mean_latency and p95_latency.",
        "buggy_code": (
            '"""Latency metric summary helpers."""\n\n\n'
            "def mean_latency(samples: list[float]) -> float:\n"
            "    return round(sum(samples) / len(samples), 2)\n\n\n"
            "def p95_latency(samples: list[float]) -> float:\n"
            "    ordered = sorted(samples)\n"
            "    idx = int(0.95 * (len(ordered) - 1))\n"
            "    return ordered[idx]\n"
        ),
        "test_code": (
            "from metric_aggregator import mean_latency, p95_latency\n\n\n"
            "def test_empty_samples_safe() -> None:\n"
            "    assert mean_latency([]) == 0.0\n"
            "    assert p95_latency([]) == 0.0\n\n\n"
            "def test_non_empty_samples() -> None:\n"
            "    assert mean_latency([10.0, 20.0, 30.0]) == 20.0\n"
            "    assert p95_latency([10.0, 20.0, 30.0, 40.0]) >= 30.0\n"
        ),
    },
}


def create_buggy_sandbox_scenario(
    scenario_id: str = "discount_calculator",
    base_dir: str | Path | None = None,
) -> tuple[Path, Path, str]:
    """Create an isolated temporary sandbox containing a buggy Python module and failing pytest suite."""
    if scenario_id not in SCENARIO_TEMPLATES:
        available = ", ".join(sorted(SCENARIO_TEMPLATES))
        raise ValueError(f"Unknown scenario '{scenario_id}'. Available: {available}")

    template = SCENARIO_TEMPLATES[scenario_id]
    if base_dir is None:
        sandbox_dir = Path(tempfile.mkdtemp(prefix=f"agentops_fix_{scenario_id}_"))
    else:
        sandbox_dir = Path(base_dir)
        sandbox_dir.mkdir(parents=True, exist_ok=True)

    module_path = sandbox_dir / template["module_name"]
    test_path = sandbox_dir / f"test_{template['module_name']}"

    module_path.write_text(template["buggy_code"], encoding="utf-8")
    test_path.write_text(template["test_code"], encoding="utf-8")
    return sandbox_dir, module_path, template["bug_description"]


def _apply_targeted_patch(
    source: str,
    pytest_output: str,
    ast_report: dict[str, Any],
) -> tuple[str, str]:
    """Apply deterministic AST/traceback-guided source repair for one defect per pass."""
    updated = source
    notes: list[str] = []

    # 1. Mutable default argument (e.g. existing: list[str] = [])
    if "existing: list[str] = []" in updated:
        updated = updated.replace(
            "def collect_tags(new_tags: list[str], existing: list[str] = []) -> list[str]:\n",
            "def collect_tags(new_tags: list[str], existing: list[str] | None = None) -> list[str]:\n"
            "    if existing is None:\n"
            "        existing = []\n",
        )
        notes.append("Replaced mutable list default with `None` sentinel initialization.")
        return updated, " ".join(notes)

    # 2. Generic mutable default fallback
    if any("mutable_default_argument" in b for b in ast_report.get("potential_bugs", [])):
        patched = re.sub(
            r"(\w+\s*:\s*list\[[^\]]+\]\s*=\s*\[\])",
            lambda m: m.group(1).split("=")[0].strip() + " | None = None",
            updated,
        )
        if patched != updated:
            notes.append("Converted mutable default argument to Optional None.")
            return patched, " ".join(notes)

    # 3. Division by zero in discount_calculator
    if (
        "def effective_discount_pct" in updated
        and "if original_price <= 0" not in updated
        and ("ZeroDivisionError" in pytest_output or "unguarded_division" in str(ast_report))
    ):
        updated = updated.replace(
            "    return round(((original_price - paid_price) / original_price) * 100.0, 2)\n",
            "    if original_price <= 0:\n"
            "        return 0.0\n"
            "    return round(((original_price - paid_price) / original_price) * 100.0, 2)\n",
        )
        notes.append("Added zero/non-positive guard on `original_price` in `effective_discount_pct`.")
        return updated, " ".join(notes)

    # 4. Out-of-range percentage validation in apply_discount
    if (
        "def apply_discount" in updated
        and "if not 0.0 <= discount_pct <= 100.0" not in updated
        and ("DID NOT RAISE" in pytest_output or "ValueError" in pytest_output or "apply_discount" in updated)
    ):
        updated = updated.replace(
            "    return round(amount * (1.0 - discount_pct / 100.0), 2)\n",
            "    if not 0.0 <= discount_pct <= 100.0:\n"
            '        raise ValueError("discount_pct must be between 0 and 100")\n'
            "    return round(amount * (1.0 - discount_pct / 100.0), 2)\n",
        )
        notes.append("Added ValueError boundary validation for `discount_pct` in `apply_discount`.")
        return updated, " ".join(notes)

    # 5. Off-by-one token bucket consume
    if "if self.tokens > amount:" in updated:
        updated = updated.replace("if self.tokens > amount:", "if self.tokens >= amount:")
        notes.append("Fixed off-by-one token comparison (`>` -> `>=`) in `TokenBucket.consume`.")
        return updated, " ".join(notes)

    # 6. Token bucket refill capacity clamp
    if "self.tokens = self.tokens + amount" in updated:
        updated = updated.replace(
            "self.tokens = self.tokens + amount",
            "self.tokens = min(self.capacity, self.tokens + amount)",
        )
        notes.append("Clamped `TokenBucket.refill` to `self.capacity`.")
        return updated, " ".join(notes)

    # 7. Exponential backoff & non-negative clamp
    if "delay = (base_delay * attempt) - jitter" in updated:
        updated = updated.replace(
            "delay = (base_delay * attempt) - jitter",
            "delay = max(0.0, (base_delay * (2 ** attempt)) - jitter)",
        )
        notes.append("Updated `compute_backoff` to exponential `2 ** attempt` and clamped at `0.0`.")
        return updated, " ".join(notes)

    # 8. Empty sequence checks in metric_aggregator
    if "def mean_latency" in updated and "if not samples:" not in updated:
        updated = updated.replace(
            "def mean_latency(samples: list[float]) -> float:\n"
            "    return round(sum(samples) / len(samples), 2)\n",
            "def mean_latency(samples: list[float]) -> float:\n"
            "    if not samples:\n"
            "        return 0.0\n"
            "    return round(sum(samples) / len(samples), 2)\n",
        )
        notes.append("Added empty sequence guard in `mean_latency`.")
        return updated, " ".join(notes)

    if "def p95_latency" in updated and "ordered = sorted(samples)\n    idx =" in updated and "if not samples:" not in updated.split("def p95_latency")[1]:
        updated = updated.replace(
            "def p95_latency(samples: list[float]) -> float:\n"
            "    ordered = sorted(samples)\n",
            "def p95_latency(samples: list[float]) -> float:\n"
            "    if not samples:\n"
            "        return 0.0\n"
            "    ordered = sorted(samples)\n",
        )
        notes.append("Added empty sequence guard in `p95_latency`.")
        return updated, " ".join(notes)

    return updated, "No further deterministic AST repair rule matched."


class CodeFixAgent:
    """LangGraph cyclic self-healing CI code repair and PR summary agent."""

    def __init__(self, router: MultiProviderRouter | None = None) -> None:
        self.router = router or MultiProviderRouter()

    def _build_graph(self, tracer: TraceCollector) -> Any:
        def diagnose_node(state: CodeFixState) -> dict[str, Any]:
            with tracer.span("diagnose_node", target_file=state["target_file"]):
                target = Path(state["target_file"])
                source = target.read_text(encoding="utf-8")
                ast_report = inspect_python_ast(source)
                pytest_res = run_pytest_in_sandbox(state["workdir"])
                return {
                    "original_source": source,
                    "current_source": source,
                    "ast_report": ast_report,
                    "initial_pytest_output": pytest_res["output"],
                    "latest_pytest_output": pytest_res["output"],
                    "passed": bool(pytest_res["passed"]),
                }

        def patch_node(state: CodeFixState) -> dict[str, Any]:
            next_iter = state["iteration"] + 1
            with tracer.span("patch_node", iteration=next_iter):
                patched_source, note = _apply_targeted_patch(
                    state["current_source"],
                    state["latest_pytest_output"],
                    state["ast_report"],
                )
                Path(state["target_file"]).write_text(patched_source, encoding="utf-8")
                diff = "".join(
                    difflib.unified_diff(
                        state["original_source"].splitlines(keepends=True),
                        patched_source.splitlines(keepends=True),
                        fromfile=f"a/{Path(state['target_file']).name}",
                        tofile=f"b/{Path(state['target_file']).name}",
                    )
                )
                ast_report = inspect_python_ast(patched_source)
                return {
                    "iteration": next_iter,
                    "current_source": patched_source,
                    "ast_report": ast_report,
                    "repair_notes": [*state["repair_notes"], note],
                    "patch_diff": diff,
                }

        def verify_node(state: CodeFixState) -> dict[str, Any]:
            with tracer.span("verify_node", iteration=state["iteration"]):
                pytest_res = run_pytest_in_sandbox(state["workdir"])
                return {
                    "latest_pytest_output": pytest_res["output"],
                    "passed": bool(pytest_res["passed"]),
                }

        def pr_summary_node(state: CodeFixState) -> dict[str, Any]:
            with tracer.span("pr_summary_node", passed=state["passed"]):
                status_badge = "PASSING" if state["passed"] else "NEEDS HUMAN REVIEW"
                notes_md = "\n".join(f"- {note}" for note in state["repair_notes"]) or "- No edits applied."
                diff_block = state["patch_diff"] or "# No source diff generated."
                pr_body = (
                    f"## Automated CI Fix Summary ({status_badge})\n\n"
                    f"**Target:** `{Path(state['target_file']).name}`  \n"
                    f"**Iterations:** {state['iteration']} / {state['max_iterations']}\n\n"
                    f"### Root Cause & Repair Steps\n{notes_md}\n\n"
                    f"### Unified Diff\n```diff\n{diff_block.strip()}\n```\n\n"
                    f"### Verification Output (`pytest`)\n```text\n{state['latest_pytest_output'].strip()}\n```\n"
                )
                return {"pr_markdown_body": pr_body}

        def should_continue(state: CodeFixState) -> str:
            if state["passed"]:
                return "pr_summary"
            if state["iteration"] >= state["max_iterations"]:
                return "pr_summary"
            return "patch"

        graph = StateGraph(CodeFixState)
        graph.add_node("diagnose", diagnose_node)
        graph.add_node("patch", patch_node)
        graph.add_node("verify", verify_node)
        graph.add_node("pr_summary", pr_summary_node)

        graph.add_edge(START, "diagnose")
        graph.add_conditional_edges(
            "diagnose",
            should_continue,
            {"patch": "patch", "pr_summary": "pr_summary"},
        )
        graph.add_edge("patch", "verify")
        graph.add_conditional_edges(
            "verify",
            should_continue,
            {"patch": "patch", "pr_summary": "pr_summary"},
        )
        graph.add_edge("pr_summary", END)
        return graph.compile()

    def run(self, request: CodeFixRequest) -> CodeFixResult:
        auto_created = not (request.target_file and request.workdir)
        if not auto_created and request.target_file and request.workdir:
            target_file = Path(request.target_file)
            workdir = Path(request.workdir)
            bug_desc = request.bug_description
        else:
            scenario_id = request.scenario_id or "discount_calculator"
            workdir, target_file, bug_desc = create_buggy_sandbox_scenario(scenario_id)

        routing = self.router.route(
            f"Fix code bug and verify pytest: {bug_desc}",
            domain_override=AgentDomain.CODE_FIX,
        )
        tracer = TraceCollector("CodeFixAgent")
        compiled = self._build_graph(tracer)

        initial_state: CodeFixState = {
            "target_file": str(target_file),
            "workdir": str(workdir),
            "bug_description": bug_desc,
            "max_iterations": request.max_iterations,
            "iteration": 0,
            "original_source": "",
            "current_source": "",
            "ast_report": {},
            "initial_pytest_output": "",
            "latest_pytest_output": "",
            "passed": False,
            "repair_notes": [],
            "patch_diff": "",
            "pr_markdown_body": "",
        }
        try:
            final_state: CodeFixState = compiled.invoke(initial_state)
        finally:
            if auto_created:
                shutil.rmtree(workdir, ignore_errors=True)

        root_cause = (
            " ".join(final_state["repair_notes"])
            if final_state["repair_notes"]
            else "All tests were already passing."
        )
        return CodeFixResult(
            target_file=str(target_file),
            workdir=str(workdir),
            bug_description=bug_desc,
            passed=final_state["passed"],
            iterations_taken=final_state["iteration"],
            initial_pytest_output=final_state["initial_pytest_output"],
            final_pytest_output=final_state["latest_pytest_output"],
            patch_diff=final_state["patch_diff"],
            root_cause_summary=root_cause,
            pr_markdown_body=final_state["pr_markdown_body"],
            routing=routing,
            trace=tracer.to_trace(),
        )
