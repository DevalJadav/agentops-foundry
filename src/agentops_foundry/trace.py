"""Structured span tracer for zero-cost latency and cost observability."""

from __future__ import annotations

import time
import uuid
from collections.abc import Iterator
from contextlib import contextmanager
from typing import Any

from agentops_foundry.models import ExecutionTrace, TraceSpan


class TraceCollector:
    """Collects wall-clock span timings and produces an ExecutionTrace."""

    def __init__(self, agent_name: str, trace_id: str | None = None) -> None:
        self.trace_id = trace_id or f"trace-{uuid.uuid4().hex[:12]}"
        self.agent_name = agent_name
        self._spans: list[TraceSpan] = []

    @contextmanager
    def span(self, name: str, **metadata: Any) -> Iterator[dict[str, Any]]:
        start = time.perf_counter()
        span_meta: dict[str, Any] = dict(metadata)
        status = "ok"
        try:
            yield span_meta
        except Exception as exc:
            status = "error"
            span_meta["error"] = f"{type(exc).__name__}: {exc}"
            raise
        finally:
            duration_ms = round((time.perf_counter() - start) * 1000.0, 3)
            self._spans.append(
                TraceSpan(
                    name=name,
                    duration_ms=duration_ms,
                    status=status,
                    metadata=span_meta,
                )
            )

    def to_trace(self) -> ExecutionTrace:
        total_ms = round(sum(s.duration_ms for s in self._spans), 3)
        return ExecutionTrace(
            trace_id=self.trace_id,
            agent_name=self.agent_name,
            spans=list(self._spans),
            total_duration_ms=total_ms,
            total_cost_usd=0.0,
        )
