"""FastMCP server hub exposing deterministic AST, pytest, corpus, and SQLite tools."""

from __future__ import annotations

import ast
import asyncio
import math
import os
import re
import sqlite3
import subprocess
import sys
from collections import Counter
from pathlib import Path
from types import SimpleNamespace
from typing import Any

try:
    from fastmcp import FastMCP
except ImportError:
    class FastMCP:  # type: ignore[no-redef]
        def __init__(self, name: str) -> None:
            self.name = name
            self._tools: list[Any] = []

        def tool(self, fn: Any) -> Any:
            self._tools.append(
                SimpleNamespace(name=fn.__name__, description=(fn.__doc__ or "").strip())
            )
            return fn

        async def list_tools(self) -> list[Any]:
            return list(self._tools)


mcp = FastMCP("agentops-foundry-hub")

RESEARCH_CORPUS: list[dict[str, str]] = [
    {
        "doc_id": "DOC-01",
        "title": "Stateful Cyclic Agent Graphs with LangGraph",
        "source": "internal://docs/langgraph-cycles",
        "content": (
            "Stateful cyclic graphs model multi-step agent reasoning with explicit typed state, "
            "conditional routing edges, and deterministic retry bounds such as max_iterations=3. "
            "Unlike linear prompt chains, cyclic graphs enable diagnose-patch-verify loops where "
            "tool feedback drives iterative self-correction before terminal exit."
        ),
    },
    {
        "doc_id": "DOC-02",
        "title": "Model Context Protocol (MCP) & Tool Standardization",
        "source": "internal://docs/mcp-architecture",
        "content": (
            "The Model Context Protocol decouples agent orchestration from execution sandboxes by "
            "exposing typed tools over stdio or HTTP via FastMCP. Standardizing AST inspection, "
            "pytest verification, corpus retrieval, and SQLite schema introspection behind MCP "
            "interfaces allows multiple specialized agents to share audited capabilities."
        ),
    },
    {
        "doc_id": "DOC-03",
        "title": "Autonomous CI Code Repair via AST and Sandbox Pytest",
        "source": "internal://docs/autonomous-code-fix",
        "content": (
            "Automated program repair pipelines combine static AST inspection with dynamic pytest "
            "execution inside isolated sandboxes. Common defects include ZeroDivisionError from "
            "missing denominator guards, mutable default arguments in Python function signatures, "
            "off-by-one token bucket checks, and negative jitter bounds in exponential backoff."
        ),
    },
    {
        "doc_id": "DOC-04",
        "title": "Adversarial Critic Loops for Citation Grounding",
        "source": "internal://docs/citation-grounding",
        "content": (
            "Adversarial critic verification inspects every sentence in a synthesized report "
            "against retrieved source documents and explicit document citation tags. Claims "
            "without sufficient lexical overlap or explicit document backing are flagged and "
            "pruned on revision, driving grounding scores toward 1.0 and reducing hallucinations."
        ),
    },
    {
        "doc_id": "DOC-05",
        "title": "Self-Healing Text-to-SQL and Schema Introspection",
        "source": "internal://docs/self-healing-sql",
        "content": (
            "Text-to-SQL agents frequently fail on first execution due to hallucinated column "
            "names or schema drift, triggering sqlite3.OperationalError exceptions. By inspecting "
            "PRAGMA table_info metadata and feeding exact tracebacks into a schema-repair node, "
            "the agent maps invalid aliases to verified columns and achieves high execution recovery."
        ),
    },
    {
        "doc_id": "DOC-06",
        "title": "Multi-Provider Cost and Latency Routing",
        "source": "internal://docs/llm-routing",
        "content": (
            "Complexity-aware model routing classifies incoming prompts into LOW, MEDIUM, and HIGH "
            "tiers before dispatch. Lightweight local engines handle trivial routing and extraction "
            "at zero marginal cost, while multi-step debugging and critic verification escalate to "
            "reasoning tiers with automatic fallback chains when primary providers fail."
        ),
    },
    {
        "doc_id": "DOC-07",
        "title": "Structured Span Observability in Production Agents",
        "source": "internal://docs/agent-observability",
        "content": (
            "Production agent platforms record hierarchical execution spans covering planning, "
            "tool invocation, verification retries, and export latency in milliseconds. Linking "
            "every trace span with cost attribution and retry counts enables systematic regression "
            "testing and quantitative benchmark tables in CI."
        ),
    },
    {
        "doc_id": "DOC-08",
        "title": "Google Drive & Pandoc Document Automation",
        "source": "internal://docs/drive-pandoc-workflows",
        "content": (
            "Research briefings compiled in Markdown can be deterministically transformed into "
            "portable HTML or PDF deliverables using Pandoc and synchronized to pinned Google "
            "Drive project folders via authenticated gdrive CLI workflows without manual copy-paste."
        ),
    },
]

_STOPWORDS: set[str] = {
    "a",
    "an",
    "and",
    "are",
    "as",
    "at",
    "be",
    "by",
    "for",
    "from",
    "has",
    "in",
    "into",
    "is",
    "it",
    "of",
    "on",
    "or",
    "such",
    "that",
    "the",
    "their",
    "this",
    "to",
    "via",
    "when",
    "with",
}


def _tokenize(text: str) -> list[str]:
    return [
        tok
        for tok in re.findall(r"[a-z0-9_]+", text.lower())
        if tok not in _STOPWORDS and len(tok) > 1
    ]


@mcp.tool
def inspect_python_ast(source_code: str) -> dict[str, Any]:
    """Parse Python source code via AST and flag functions, branches, and potential bug patterns."""
    try:
        tree = ast.parse(source_code)
    except SyntaxError as exc:
        return {
            "valid_syntax": False,
            "error": f"SyntaxError at line {exc.lineno}: {exc.msg}",
            "functions": [],
            "potential_bugs": ["syntax_error"],
        }

    functions: list[dict[str, Any]] = []
    potential_bugs: list[str] = []

    for node in ast.walk(tree):
        if isinstance(node, ast.FunctionDef):
            has_if = any(isinstance(child, ast.If) for child in ast.walk(node))
            has_div = any(
                isinstance(child, ast.BinOp)
                and isinstance(child.op, (ast.Div, ast.FloorDiv, ast.Mod))
                for child in ast.walk(node)
            )
            mutable_defaults = [
                type(default).__name__
                for default in [*node.args.defaults, *node.args.kw_defaults]
                if isinstance(default, (ast.List, ast.Dict, ast.Set))
            ]
            if mutable_defaults:
                potential_bugs.append(
                    f"mutable_default_argument in `{node.name}` ({', '.join(mutable_defaults)})"
                )
            if has_div and not has_if:
                potential_bugs.append(f"unguarded_division in `{node.name}`")

            calls = [
                child.func.id
                for child in ast.walk(node)
                if isinstance(child, ast.Call) and isinstance(child.func, ast.Name)
            ]
            if "len" in calls and has_div and not has_if:
                potential_bugs.append(f"empty_sequence_division_risk in `{node.name}`")

            functions.append(
                {
                    "name": node.name,
                    "lineno": node.lineno,
                    "args": [arg.arg for arg in node.args.args],
                    "has_conditional_guard": has_if,
                    "has_division": has_div,
                    "mutable_defaults": mutable_defaults,
                }
            )

    return {
        "valid_syntax": True,
        "function_count": len(functions),
        "functions": functions,
        "potential_bugs": sorted(set(potential_bugs)),
    }


@mcp.tool
def run_pytest_in_sandbox(workdir: str, target: str | None = None) -> dict[str, Any]:
    """Run pytest inside an isolated sandbox directory without recursing into outer suites."""
    sandbox_path = Path(workdir).resolve()
    if not sandbox_path.exists():
        return {
            "passed": False,
            "exit_code": 2,
            "output": f"Sandbox directory does not exist: {sandbox_path}",
        }

    cmd = [
        sys.executable,
        "-m",
        "pytest",
        "-q",
        "--noconftest",
        "-o",
        "addopts=",
    ]
    if target:
        cmd.append(target)

    env = dict(os.environ)
    env["PYTHONPATH"] = str(sandbox_path)
    env.pop("PYTEST_CURRENT_TEST", None)

    proc = subprocess.run(
        cmd,
        cwd=str(sandbox_path),
        env=env,
        capture_output=True,
        text=True,
        timeout=30,
    )
    combined_output = (proc.stdout + "\n" + proc.stderr).strip()
    return {
        "passed": proc.returncode == 0,
        "exit_code": proc.returncode,
        "output": combined_output,
    }


def _load_extra_local_docs(extra_dir: str | None = None) -> list[dict[str, str]]:
    if not extra_dir:
        return []
    base = Path(extra_dir)
    if not base.exists():
        return []
    docs: list[dict[str, str]] = []
    for idx, path in enumerate(sorted(base.glob("*.md")), start=1):
        docs.append(
            {
                "doc_id": f"LOCAL-{idx:02d}",
                "title": path.stem.replace("_", " ").title(),
                "source": f"file://{path}",
                "content": path.read_text(encoding="utf-8")[:2000],
            }
        )
    return docs


@mcp.tool
def search_research_corpus(
    query: str,
    top_k: int = 3,
    extra_docs_dir: str | None = None,
) -> list[dict[str, Any]]:
    """Rank internal and local research documents via BM25-style TF-IDF lexical scoring."""
    docs = [*RESEARCH_CORPUS, *_load_extra_local_docs(extra_docs_dir)]
    query_terms = _tokenize(query)
    if not query_terms:
        return [
            {
                **doc,
                "relevance_score": 0.1,
            }
            for doc in docs[:top_k]
        ]

    doc_tokens = [_tokenize(f"{d['title']} {d['content']}") for d in docs]
    total_docs = len(docs)
    avg_len = sum(len(t) for t in doc_tokens) / max(1, total_docs)

    df: Counter[str] = Counter()
    for toks in doc_tokens:
        for unique_tok in set(toks):
            df[unique_tok] += 1

    k1 = 1.5
    b = 0.75
    scored: list[dict[str, Any]] = []
    for doc, toks in zip(docs, doc_tokens, strict=True):
        tf = Counter(toks)
        doc_len = max(1, len(toks))
        score = 0.0
        for term in query_terms:
            if term not in tf:
                continue
            idf = math.log(1.0 + (total_docs - df[term] + 0.5) / (df[term] + 0.5))
            freq = tf[term]
            denom = freq + k1 * (1.0 - b + b * (doc_len / max(1.0, avg_len)))
            score += idf * ((freq * (k1 + 1.0)) / denom)
        scored.append(
            {
                "doc_id": doc["doc_id"],
                "title": doc["title"],
                "source": doc["source"],
                "content": doc["content"],
                "relevance_score": round(score, 4),
            }
        )

    scored.sort(key=lambda item: item["relevance_score"], reverse=True)
    return scored[:top_k]


@mcp.tool
def verify_claim_grounding(claim: str, source_docs: list[dict[str, Any]]) -> dict[str, Any]:
    """Audit whether a claim sentence is backed by cited [DOC-XX] identifiers and token overlap."""
    cited_ids = re.findall(r"\[(DOC-\d+|LOCAL-\d+)\]", claim)
    doc_map = {d["doc_id"]: d for d in source_docs if "doc_id" in d}

    if not cited_ids:
        return {
            "supported": False,
            "cited_doc_ids": [],
            "overlap_score": 0.0,
            "reason": "Missing explicit source citation tag [DOC-XX].",
        }

    missing_ids = [doc_id for doc_id in cited_ids if doc_id not in doc_map]
    if missing_ids:
        return {
            "supported": False,
            "cited_doc_ids": cited_ids,
            "overlap_score": 0.0,
            "reason": f"Cited unknown or unretrieved document(s): {', '.join(missing_ids)}.",
        }

    cleaned_claim = re.sub(r"\[(DOC-\d+|LOCAL-\d+)\]", "", claim)
    claim_terms = set(_tokenize(cleaned_claim))
    if not claim_terms:
        return {
            "supported": False,
            "cited_doc_ids": cited_ids,
            "overlap_score": 0.0,
            "reason": "Claim has no verifiable content terms.",
        }

    source_terms: set[str] = set()
    for doc_id in cited_ids:
        doc = doc_map[doc_id]
        source_terms.update(_tokenize(f"{doc.get('title', '')} {doc.get('content', '')}"))

    overlap = len(claim_terms & source_terms) / len(claim_terms)
    overlap_score = round(overlap, 3)
    supported = overlap_score >= 0.35

    return {
        "supported": supported,
        "cited_doc_ids": cited_ids,
        "overlap_score": overlap_score,
        "reason": (
            f"Verified against {', '.join(cited_ids)} (overlap={overlap_score:.2f})."
            if supported
            else f"Insufficient lexical grounding against {', '.join(cited_ids)} (overlap={overlap_score:.2f} < 0.35)."
        ),
    }


@mcp.tool
def inspect_sqlite_schema(db_path: str) -> dict[str, Any]:
    """Inspect SQLite database tables, column definitions, and row counts."""
    path = Path(db_path)
    if not path.exists():
        return {"error": f"SQLite database not found: {db_path}", "tables": {}}

    conn = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
    try:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' ORDER BY name"
        )
        table_names = [row[0] for row in cursor.fetchall()]

        tables: dict[str, Any] = {}
        for table in table_names:
            cursor.execute(f"PRAGMA table_info({table})")
            cols = [
                {
                    "name": col[1],
                    "type": col[2],
                    "notnull": bool(col[3]),
                    "pk": bool(col[5]),
                }
                for col in cursor.fetchall()
            ]
            cursor.execute(f"SELECT COUNT(*) FROM {table}")
            row_count = int(cursor.fetchone()[0])
            tables[table] = {"columns": cols, "row_count": row_count}

        return {"db_path": str(path), "tables": tables}
    finally:
        conn.close()


@mcp.tool
def execute_sqlite_query(db_path: str, sql: str) -> dict[str, Any]:
    """Execute a read-only SQL query against SQLite, returning rows or exact sqlite3 traceback."""
    stripped = sql.strip()
    upper = stripped.upper()
    if not (upper.startswith("SELECT") or upper.startswith("WITH") or upper.startswith("PRAGMA")):
        return {
            "succeeded": False,
            "error": "SecurityError: Only read-only SELECT, WITH, or PRAGMA queries are permitted.",
            "columns": [],
            "rows": [],
            "row_count": 0,
        }

    path = Path(db_path)
    if not path.exists():
        return {
            "succeeded": False,
            "error": f"FileNotFoundError: Database {db_path} does not exist.",
            "columns": [],
            "rows": [],
            "row_count": 0,
        }

    conn = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    try:
        cursor = conn.cursor()
        cursor.execute(stripped)
        fetched = cursor.fetchall()
        columns = [desc[0] for desc in cursor.description] if cursor.description else []
        rows = [dict(row) for row in fetched]
        return {
            "succeeded": True,
            "error": None,
            "columns": columns,
            "rows": rows,
            "row_count": len(rows),
        }
    except sqlite3.Error as exc:
        return {
            "succeeded": False,
            "error": f"{type(exc).__name__}: {exc}",
            "columns": [],
            "rows": [],
            "row_count": 0,
        }
    finally:
        conn.close()


def get_registered_tools_metadata() -> list[dict[str, str]]:
    """Return registered FastMCP tool names and descriptions cleanly from sync or async contexts."""

    async def _fetch() -> list[dict[str, str]]:
        tools = await mcp.list_tools()
        return [
            {"name": t.name, "description": (t.description or "").strip()}
            for t in tools
        ]

    try:
        asyncio.get_running_loop()
    except RuntimeError:
        return asyncio.run(_fetch())

    # Fallback if called inside an active event loop without await
    return [
        {"name": fn.__name__, "description": (fn.__doc__ or "").strip()}
        for fn in (
            inspect_python_ast,
            run_pytest_in_sandbox,
            search_research_corpus,
            verify_claim_grounding,
            inspect_sqlite_schema,
            execute_sqlite_query,
        )
    ]
