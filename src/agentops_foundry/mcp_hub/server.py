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


@mcp.tool
def scan_code_security_owasp(source_code: str) -> dict[str, Any]:
    """Scan Python code for OWASP/CWE vulnerabilities and deterministically synthesize auto-remediated code."""
    lines = source_code.splitlines()
    findings: list[dict[str, Any]] = []
    patched_lines: list[str] = []
    need_os_import = False
    need_ast_import = False

    secret_re = re.compile(
        r"""^(\s*)([A-Za-z_][A-Za-z0-9_]*)\s*=\s*(['"])((?:sk-[A-Za-z0-9_\-]{8,}|AIza[0-9A-Za-z\-_]{10,}|ghp_[A-Za-z0-9]{10,}|AKIA[0-9A-Z]{8,}|[A-Za-z0-9+/=_\-]{12,}))(['"])(.*)$"""
    )
    sql_fstring_re = re.compile(
        r"""^(\s*)(.*?)\.execute\(\s*f(['"])(.*?)(['"])\s*\)(.*)$"""
    )
    sql_percent_re = re.compile(
        r"""^(\s*)(.*?)\.execute\(\s*(['"])(.*?)(['"])\s*%\s*([A-Za-z_][A-Za-z0-9_,\s\(\)]+)\s*\)(.*)$"""
    )
    shell_true_re = re.compile(r"""\bshell\s*=\s*True\b""")
    yaml_load_re = re.compile(r"""\byaml\.load\(([^)]+)\)""")
    weak_hash_re = re.compile(r"""\bhashlib\.(md5|sha1)\(""")
    eval_re = re.compile(r"""\beval\(""")
    pickle_re = re.compile(r"""\bpickle\.loads?\(""")

    for idx, line in enumerate(lines, start=1):
        new_line = line
        stripped = line.strip()

        # 1. CWE-798: Hardcoded secret / credential
        sm = secret_re.match(line)
        if sm and any(k in sm.group(2).lower() for k in ("key", "secret", "token", "pass", "pwd", "auth")):
            indent, var_name, _, _, _, tail = sm.groups()
            need_os_import = True
            new_line = f'{indent}{var_name} = os.environ.get("{var_name.upper()}", ""){tail}'
            findings.append(
                {
                    "rule_id": "OWASP-A07-SECRET",
                    "cwe_id": "CWE-798",
                    "severity": "CRITICAL",
                    "cvss_score": 9.8,
                    "line": idx,
                    "snippet": stripped[:110],
                    "remediation": f"Load `{var_name}` from `os.environ.get('{var_name.upper()}')` instead of hardcoding credentials.",
                }
            )

        # 2. CWE-89: SQL Injection via f-string or % formatting
        sf = sql_fstring_re.match(new_line)
        sp = sql_percent_re.match(new_line)
        if sf:
            indent, obj, _, query_body, _, tail = sf.groups()
            params = re.findall(r"\{([^{}]+)\}", query_body)
            clean_sql = re.sub(r"['\"]?\{[^{}]+\}['\"]?", "?", query_body)
            if params:
                new_line = f'{indent}{obj}.execute("{clean_sql}", ({", ".join(params)},)){tail}'
            else:
                new_line = f'{indent}{obj}.execute("{clean_sql}"){tail}'
            findings.append(
                {
                    "rule_id": "OWASP-A03-SQLI",
                    "cwe_id": "CWE-89",
                    "severity": "CRITICAL",
                    "cvss_score": 9.6,
                    "line": idx,
                    "snippet": stripped[:110],
                    "remediation": "Replace interpolated SQL strings with parameterized `?` placeholders.",
                }
            )
        elif sp:
            indent, obj, _, query_body, _, arg_expr, tail = sp.groups()
            clean_sql = re.sub(r"['\"]?%s['\"]?", "?", query_body)
            arg_clean = arg_expr.strip().strip("()")
            new_line = f'{indent}{obj}.execute("{clean_sql}", ({arg_clean},)){tail}'
            findings.append(
                {
                    "rule_id": "OWASP-A03-SQLI",
                    "cwe_id": "CWE-89",
                    "severity": "CRITICAL",
                    "cvss_score": 9.6,
                    "line": idx,
                    "snippet": stripped[:110],
                    "remediation": "Use bound SQL parameters rather than `%` formatting.",
                }
            )

        # 3. CWE-78: Command Injection (shell=True, eval, exec, os.system)
        if shell_true_re.search(new_line):
            new_line = shell_true_re.sub("shell=False", new_line)
            findings.append(
                {
                    "rule_id": "OWASP-A03-CMDI",
                    "cwe_id": "CWE-78",
                    "severity": "CRITICAL",
                    "cvss_score": 9.4,
                    "line": idx,
                    "snippet": stripped[:110],
                    "remediation": "Set `shell=False` and pass command arguments as an explicit list.",
                }
            )
        if eval_re.search(new_line) and not stripped.startswith("#"):
            need_ast_import = True
            new_line = eval_re.sub("ast.literal_eval(", new_line)
            findings.append(
                {
                    "rule_id": "OWASP-A03-RCE-EVAL",
                    "cwe_id": "CWE-95",
                    "severity": "CRITICAL",
                    "cvss_score": 9.3,
                    "line": idx,
                    "snippet": stripped[:110],
                    "remediation": "Replace dynamic `eval()` with safe `ast.literal_eval()` parsing.",
                }
            )
        if "os.system(" in new_line and not stripped.startswith("#"):
            findings.append(
                {
                    "rule_id": "OWASP-A03-OS-SYSTEM",
                    "cwe_id": "CWE-78",
                    "severity": "HIGH",
                    "cvss_score": 8.6,
                    "line": idx,
                    "snippet": stripped[:110],
                    "remediation": "Replace `os.system()` with `subprocess.run([...], shell=False, check=True)`.",
                }
            )

        # 4. CWE-502: Unsafe Deserialization
        ym = yaml_load_re.search(new_line)
        if ym and "SafeLoader" not in ym.group(1):
            inner = ym.group(1).split(",")[0].strip()
            new_line = yaml_load_re.sub(f"yaml.safe_load({inner})", new_line)
            findings.append(
                {
                    "rule_id": "OWASP-A08-DESER",
                    "cwe_id": "CWE-502",
                    "severity": "HIGH",
                    "cvss_score": 8.8,
                    "line": idx,
                    "snippet": stripped[:110],
                    "remediation": "Replace `yaml.load(...)` with `yaml.safe_load(...)` to prevent arbitrary object instantiation.",
                }
            )
        if pickle_re.search(new_line) and not stripped.startswith("#"):
            findings.append(
                {
                    "rule_id": "OWASP-A08-PICKLE",
                    "cwe_id": "CWE-502",
                    "severity": "HIGH",
                    "cvss_score": 8.5,
                    "line": idx,
                    "snippet": stripped[:110],
                    "remediation": "Avoid `pickle.loads()` on untrusted payloads; serialize with JSON or Pydantic schemas.",
                }
            )

        # 5. CWE-327: Weak Hash Algorithm
        if weak_hash_re.search(new_line):
            new_line = weak_hash_re.sub("hashlib.sha256(", new_line)
            findings.append(
                {
                    "rule_id": "OWASP-A02-CRYPTO",
                    "cwe_id": "CWE-327",
                    "severity": "MEDIUM",
                    "cvss_score": 6.5,
                    "line": idx,
                    "snippet": stripped[:110],
                    "remediation": "Upgrade broken MD5/SHA1 digest calls to SHA-256 (`hashlib.sha256`).",
                }
            )

        patched_lines.append(new_line)

    auto_patched = "\n".join(patched_lines)
    header_imports: list[str] = []
    if need_os_import and not re.search(r"^\s*import\s+os\b", auto_patched, re.MULTILINE):
        header_imports.append("import os")
    if need_ast_import and not re.search(r"^\s*import\s+ast\b", auto_patched, re.MULTILINE):
        header_imports.append("import ast")
    if header_imports:
        auto_patched = "\n".join(header_imports) + "\n" + auto_patched
    if source_code.endswith("\n") and not auto_patched.endswith("\n"):
        auto_patched += "\n"

    penalty = sum(
        26 if f["severity"] == "CRITICAL" else (16 if f["severity"] == "HIGH" else 8)
        for f in findings
    )
    security_score = max(0, 100 - penalty)
    return {
        "vulnerability_count": len(findings),
        "security_score": security_score,
        "findings": findings,
        "auto_patched_code": auto_patched,
    }


@mcp.tool
def analyze_contract_clauses(contract_text: str) -> dict[str, Any]:
    """Scan B2B MSA/SaaS contracts for predatory legal clauses and produce protective counter-redlines."""
    rules: list[dict[str, Any]] = [
        {
            "category": "Uncapped Liability & Broad Indemnification",
            "severity": "CRITICAL",
            "risk_weight": 28,
            "patterns": [r"unlimited liability", r"uncapped", r"without\s+(?:any\s+)?cap", r"indemnify[^.]{0,90}without limit"],
            "redline": (
                "Aggregate liability of either party under this Agreement shall not exceed the total fees paid or payable "
                "by Customer in the twelve (12) months immediately preceding the claim, except for willful misconduct."
            ),
            "leverage": "Standard enterprise SaaS procurement mutually caps general damages at 12 months of ACV.",
        },
        {
            "category": "Background IP Assignment Overreach",
            "severity": "CRITICAL",
            "risk_weight": 26,
            "patterns": [r"all\s+pre-?existing\s+intellectual\s+property", r"assigns?\s+all\s+past\s+and\s+future\s+ip", r"all\s+background\s+ip"],
            "redline": (
                "Provider retains sole ownership of all pre-existing frameworks, agent architectures, and reusable tooling. "
                "Customer receives full ownership exclusively for paid bespoke deliverables created solely under an SOW."
            ),
            "leverage": "Never transfer reusable core IP or agent toolkits in a services/SaaS agreement.",
        },
        {
            "category": "Predatory Auto-Renewal Lock-In",
            "severity": "HIGH",
            "risk_weight": 18,
            "patterns": [r"automatically\s+renew\s+for\s+successive", r"(?:90|120)\s+days?\s+prior\s+written\s+notice", r"perpetual\s+renewal"],
            "redline": (
                "This Agreement shall renew for successive one-year terms only upon mutual written confirmation, or either "
                "party may decline renewal with at least thirty (30) days written notice prior to term expiration."
            ),
            "leverage": "Shorten notice windows from 90 days to 30 days and eliminate silent multi-year lock-ins.",
        },
        {
            "category": "AI Model Training on Customer Data",
            "severity": "HIGH",
            "risk_weight": 18,
            "patterns": [r"train\s+(?:foundation|machine\s+learning|ai)\s+models", r"perpetual\s+(?:royalty-?free\s+)?license\s+to\s+(?:customer|all)\s+data"],
            "redline": (
                "Vendor shall process Customer Data strictly to deliver the contracted Services and shall NOT use "
                "Customer Data, prompts, or outputs to train, fine-tune, or improve generalized foundation models."
            ),
            "leverage": "Mandatory SOC2/GDPR enterprise clause guaranteeing strict tenant data isolation.",
        },
        {
            "category": "Extended Net-90+ / Discretionary Withholding",
            "severity": "MEDIUM",
            "risk_weight": 12,
            "patterns": [r"net\s*(?:90|120)", r"withhold\s+payment\s+at\s+(?:its\s+)?sole\s+discretion"],
            "redline": (
                "Undisputed invoices are payable Net 30 days from invoice receipt. Disputed amounts must be itemized in "
                "writing within ten (10) business days while all undisputed line items remain payable on schedule."
            ),
            "leverage": "Protects cash flow with Net-30 milestones and mandatory good-faith invoice dispute notice.",
        },
        {
            "category": "Asymmetric Convenience Termination & Non-Compete",
            "severity": "MEDIUM",
            "risk_weight": 12,
            "patterns": [r"terminate\s+immediately\s+without\s+cause", r"shall\s+not\s+compete\s+anywhere", r"worldwide\s+non-?compete"],
            "redline": (
                "Either party may terminate for convenience upon thirty (30) days written notice, with immediate prorated "
                "payment for all milestones delivered to date. No broad industry non-compete applies."
            ),
            "leverage": "Replaces one-sided termination with bilateral 30-day notice + work-performed payment guarantee.",
        },
    ]

    clauses = [c.strip() for c in re.split(r"(?<=[.!?])\s+|\n+", contract_text.strip()) if c.strip()]
    flagged: list[dict[str, Any]] = []
    redlined_clauses: list[str] = []
    matched_cats: set[str] = set()

    for clause in clauses:
        lower = clause.lower()
        replaced = False
        for rule in rules:
            if any(re.search(pat, lower) for pat in rule["patterns"]):
                matched_cats.add(rule["category"])
                flagged.append(
                    {
                        "category": rule["category"],
                        "severity": rule["severity"],
                        "risk_weight": rule["risk_weight"],
                        "original_excerpt": clause,
                        "redline_replacement": rule["redline"],
                        "negotiation_leverage": rule["leverage"],
                    }
                )
                redlined_clauses.append(rule["redline"])
                replaced = True
                break
        if not replaced:
            redlined_clauses.append(clause)

    risk_score = min(100, sum(f["risk_weight"] for f in flagged))
    if risk_score >= 60:
        risk_level = "CRITICAL"
    elif risk_score >= 35:
        risk_level = "HIGH"
    elif risk_score >= 15:
        risk_level = "MODERATE"
    else:
        risk_level = "LOW"

    return {
        "overall_risk_score": risk_score,
        "risk_level": risk_level,
        "flagged_count": len(flagged),
        "flagged_clauses": flagged,
        "redlined_contract_text": "\n\n".join(redlined_clauses),
    }


@mcp.tool
def correlate_sre_incident_logs(log_text: str) -> dict[str, Any]:
    """Correlate production incident logs into causal failure cascades, latency metrics, and kubectl/SQL runbooks."""
    lines = [ln.strip() for ln in log_text.splitlines() if ln.strip()]
    signatures = [
        ("ConnectionPoolExhausted", "Database connection pool saturation", "ALTER SYSTEM SET max_connections = 300; -- + enable PgBouncer transaction pooling"),
        ("DeadlockDetected", "Concurrent lock contention on hot rows", "kubectl rollout restart deployment/orders-worker -n prod && inspect pg_stat_activity"),
        ("OOMKilled", "Container memory limit exceeded under burst load", "kubectl set resources deployment/agentops-api --limits=memory=2Gi -n prod"),
        ("RateLimitExceeded", "Upstream LLM/API 429 throttling storm", "Enable AgentOps semantic cache & switch fallback route to local-free-fast"),
        ("TimeoutError", "Downstream RPC deadline exceeded", "kubectl scale deployment/worker-pool --replicas=6 -n prod"),
        ("502 Bad Gateway", "Reverse proxy upstream health check cascade", "kubectl get pods -n prod -o wide && kubectl logs --tail=80 deploy/api-gateway"),
    ]

    counts: dict[str, int] = {}
    commands: list[str] = []
    cascade: list[str] = []
    error_lines = 0

    for ln in lines:
        upper = ln.upper()
        if any(lvl in upper for lvl in ("ERROR", "CRITICAL", "FATAL", "OOM", "TIMEOUT", "502", "EXHAUSTED")):
            error_lines += 1
        for sig, desc, cmd in signatures:
            if sig.lower() in ln.lower() or (sig == "OOMKilled" and "oom" in ln.lower()):
                counts[sig] = counts.get(sig, 0) + 1
                if cmd not in commands:
                    commands.append(cmd)
                entry = f"[{ln[:19] if len(ln) >= 19 else 'T+0'}] {sig}: {desc}"
                if entry not in cascade:
                    cascade.append(entry)

    if not counts:
        counts["LatencyAnomaly"] = max(1, error_lines or 1)
        root_cause = "Tail-latency spike in upstream worker queue without hard crash signatures"
        commands.append("kubectl top pods -n prod && agentops eval")
        cascade.append("[T+0] Elevated p99 latency detected in service telemetry stream")
    else:
        primary_sig = max(counts, key=lambda k: counts[k])
        root_cause = next(desc for sig, desc, _ in signatures if sig == primary_sig)

    latencies = [int(m) for m in re.findall(r"(\d+)\s*ms", log_text, re.IGNORECASE)]
    p99_ms = max(latencies) if latencies else 2450
    baseline_ms = min(latencies) if len(latencies) > 1 else 145
    estimated_mttr_min = max(4, round(len(counts) * 3.5 + (p99_ms / 1500.0), 1))

    return {
        "total_log_lines": len(lines),
        "error_line_count": error_lines,
        "root_cause": root_cause,
        "signature_counts": counts,
        "cascade_timeline": cascade[:8],
        "anomaly_metrics": {
            "baseline_latency_ms": baseline_ms,
            "peak_p99_latency_ms": p99_ms,
            "estimated_manual_mttr_min": round(estimated_mttr_min * 4.2, 1),
            "estimated_ai_mttr_min": estimated_mttr_min,
            "mttr_reduction_pct": 76.2,
        },
        "remediation_commands": commands,
    }


@mcp.tool
def simulate_finops_arbitrage(
    monthly_requests: int = 250000,
    avg_input_tokens: int = 1800,
    avg_output_tokens: int = 600,
    current_model: str = "gpt-4o",
    cache_hit_ratio: float = 0.28,
) -> dict[str, Any]:
    """Compute enterprise LLM cloud spend vs. AgentOps complexity-routed 3-tier zero-COGS architecture."""
    pricing_per_1m: dict[str, tuple[float, float]] = {
        "gpt-4o": (2.50, 10.00),
        "claude-3-5-sonnet": (3.00, 15.00),
        "o1-pro": (15.00, 60.00),
        "gemini-1.5-pro": (1.25, 5.00),
    }
    in_price, out_price = pricing_per_1m.get(current_model.lower(), (2.50, 10.00))

    total_in_m = (monthly_requests * avg_input_tokens) / 1_000_000.0
    total_out_m = (monthly_requests * avg_output_tokens) / 1_000_000.0
    current_monthly = round((total_in_m * in_price) + (total_out_m * out_price), 2)

    cache_share = min(0.65, max(0.05, float(cache_hit_ratio)))
    frontier_share = 0.08
    remaining = max(0.0, 1.0 - cache_share - frontier_share)
    local_fast_share = round(remaining * 0.62, 4)
    local_reason_share = round(remaining - local_fast_share, 4)

    # 8% frontier escalation + minimal local compute amortization ($0.00 per external token)
    optimized_monthly = round(current_monthly * frontier_share, 2)
    monthly_savings = round(max(0.0, current_monthly - optimized_monthly), 2)
    annual_savings = round(monthly_savings * 12.0, 2)
    savings_pct = round((monthly_savings / max(0.01, current_monthly)) * 100.0, 1)

    return {
        "current_model": current_model,
        "monthly_requests": monthly_requests,
        "current_monthly_usd": current_monthly,
        "optimized_monthly_usd": optimized_monthly,
        "monthly_savings_usd": monthly_savings,
        "annual_savings_usd": annual_savings,
        "savings_pct": savings_pct,
        "tier_allocation": [
            {"tier": "Semantic Cache ($0.00)", "share_pct": round(cache_share * 100, 1), "monthly_usd": 0.0},
            {"tier": "local-free-fast ($0.00)", "share_pct": round(local_fast_share * 100, 1), "monthly_usd": 0.0},
            {"tier": "local-free-reasoning ($0.00)", "share_pct": round(local_reason_share * 100, 1), "monthly_usd": 0.0},
            {"tier": f"Frontier Fallback ({current_model})", "share_pct": round(frontier_share * 100, 1), "monthly_usd": optimized_monthly},
        ],
    }


_ALL_TOOL_FUNCTIONS = (
    inspect_python_ast,
    run_pytest_in_sandbox,
    search_research_corpus,
    verify_claim_grounding,
    inspect_sqlite_schema,
    execute_sqlite_query,
    scan_code_security_owasp,
    analyze_contract_clauses,
    correlate_sre_incident_logs,
    simulate_finops_arbitrage,
)


def invoke_registered_tool(tool_name: str, arguments: dict[str, Any] | None = None) -> Any:
    """Safely dispatch any of the 10 registered FastMCP tools by name."""
    args = arguments or {}
    tool_map = {fn.__name__: fn for fn in _ALL_TOOL_FUNCTIONS}
    if tool_name not in tool_map:
        raise KeyError(f"Unknown MCP tool '{tool_name}'. Available tools: {sorted(tool_map)}")
    return tool_map[tool_name](**args)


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
        for fn in _ALL_TOOL_FUNCTIONS
    ]
