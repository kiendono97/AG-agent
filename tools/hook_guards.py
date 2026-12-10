#!/usr/bin/env python3
"""
Antigravity Lifecycle Hook Handler for the Biomedical Research Operating System.

Implements strict protojson-compatible input/output contracts for:
1. SessionStart: Locates any mounted private `research_os/` directory and injects a
   compact startup summary (active context, retracted hypotheses never to revive,
   latest ADR count, and outstanding questions pointer).
2. PreToolUse: Enforces Operating Instruction §5 & §8 data-security guardrails:
   - DENY committing raw omics data archives or secret files.
   - DENY writing confidential PhD `research_os/` payloads into public repos
     (`AG-agent` or `bioinformatics-compute-engine`).
   - DENY overwriting existing files inside `data/raw/`.
   - FORCE_ASK before `git push`, `gh pr create/merge`, `gh release`, `gh workflow run`,
     or destructive removal of raw/results directories.

Zero third-party dependencies (stdlib only) for <25ms execution on every tool step.
"""

from __future__ import annotations

import json
import os
import re
import sys
from pathlib import Path
from typing import Any


PUBLIC_REPO_MARKERS = ("/AG-agent/", "/bioinformatics-compute-engine/")
FORBIDDEN_GIT_ADD_EXT_RE = re.compile(
    r"\bgit\s+add\b[^\n]*\.(fastq|fq|bam|cram|sra|cel|h5ad)(\.gz)?\b"
    r"|\bgit\s+add\b[^\n]*(^|\s)(\.env|.*credentials.*\.json|.*secret.*)\b",
    re.IGNORECASE,
)
FORCE_ASK_CMD_PATTERNS = [
    (
        re.compile(r"\bgit\b(?:\s+-C\s+\S+)?\s+push\b"),
        "Pushing git commits to remote GitHub requires explicit researcher approval (Instruction §8).",
    ),
    (
        re.compile(r"\bgh\s+(pr\s+(create|merge)|release\s+create|workflow\s+run|issue\s+create)\b"),
        "External GitHub write or public GitHub Actions workflow dispatch requires explicit researcher approval (Instruction §8).",
    ),
    (
        re.compile(r"\brm\s+-[^\n]*r[^\n]*\s+[^\n]*(data/raw|results/tables|research_os)\b"),
        "Deleting raw data, verified result tables, or persistent research_os registries requires explicit researcher approval.",
    ),
]


def _find_research_os_dirs(payload: dict[str, Any]) -> list[Path]:
    candidates: list[Path] = []
    env_dir = os.environ.get("BIO_RESEARCH_OS_DIR")
    if env_dir:
        candidates.append(Path(env_dir))

    ws_paths = payload.get("workspacePaths") or []
    cwd = payload.get("cwd")
    if cwd:
        ws_paths = list(ws_paths) + [cwd]

    seen: set[Path] = set()
    found: list[Path] = []
    for base_str in ws_paths:
        base = Path(base_str)
        search_roots = [base]
        if base.is_dir():
            # Check immediate children and owner/repo grandchildren (e.g. /home/antigravity/kiendono97/*)
            for child in sorted(base.iterdir()):
                if child.is_dir() and not child.name.startswith("."):
                    search_roots.append(child)
                    for grand in sorted(child.iterdir()):
                        if grand.is_dir() and not grand.name.startswith("."):
                            search_roots.append(grand)
        for root in search_roots:
            ros = root / "research_os"
            candidates.append(ros)

    for ros in candidates:
        try:
            resolved = ros.resolve()
        except OSError:
            continue
        if resolved not in seen and resolved.is_dir():
            seen.add(resolved)
            found.append(resolved)
    return found


def _extract_retracted_hypotheses(hyp_file: Path) -> list[str]:
    if not hyp_file.is_file():
        return []
    text = hyp_file.read_text(encoding="utf-8", errors="replace")
    retracted: list[str] = []
    # Lightweight line scan (no PyYAML required in bare stdlib hook)
    current_id = ""
    current_title = ""
    for line in text.splitlines():
        m_id = re.match(r"^\s*-\s*id:\s*[\"']?([^\"'\n]+)[\"']?", line)
        if m_id:
            current_id = m_id.group(1).strip()
            current_title = ""
            continue
        m_title = re.match(r"^\s*title:\s*[\"']?([^\"'\n]+)[\"']?", line)
        if m_title:
            current_title = m_title.group(1).strip()
            continue
        m_status = re.match(r"^\s*status:\s*[\"']?([^\"'\n]+)[\"']?", line)
        if m_status and "retracted" in m_status.group(1).lower() and current_id:
            label = f"{current_id} ({current_title})" if current_title else current_id
            retracted.append(label)
    return retracted


def _handle_session_start(payload: dict[str, Any]) -> dict[str, Any]:
    ros_dirs = _find_research_os_dirs(payload)
    if not ros_dirs:
        return {}

    lines = [
        "[Biomedical Research OS — Automatic Context Recovery Notice]",
        "Mandatory pre-task context recovery is active (Operating Instruction §2).",
    ]
    for ros in ros_dirs:
        lines.append(f"- Active private knowledge base: {ros}")
        mrc = ros / "MASTER_RESEARCH_CONTEXT.md"
        if mrc.is_file():
            lines.append(f"  * Read before substantial tasks: {mrc}")
        med = ros / "mechanistic_evidence_db.jsonl"
        if med.is_file():
            count = sum(1 for ln in med.read_text(encoding="utf-8", errors="replace").splitlines() if ln.strip())
            lines.append(f"  * Mechanistic Evidence DB: {count} verified primary experimental entries ({med.name})")
        retracted = _extract_retracted_hypotheses(ros / "HYPOTHESIS_REGISTRY.yaml")
        if retracted:
            lines.append("  * RETRACTED / FALSIFIED CLAIMS (DO NOT REVIVE): " + "; ".join(retracted))
        oq = ros / "OUTSTANDING_QUESTIONS.md"
        if oq.is_file():
            lines.append(f"  * Review open bottlenecks & decision history: {ros / 'DECISION_LOG.md'} and {oq}")

    return {
        "injectSteps": [
            {
                "systemMessage": {
                    "systemMessage": "\n".join(lines)
                }
            }
        ]
    }


def _handle_pre_tool_use(payload: dict[str, Any]) -> dict[str, Any]:
    tool_call = payload.get("toolCall") or {}
    tool_name = str(tool_call.get("name") or "")
    args = tool_call.get("args") or {}

    if tool_name == "run_command":
        cmd = str(args.get("CommandLine") or "")
        if FORBIDDEN_GIT_ADD_EXT_RE.search(cmd):
            return {
                "decision": "deny",
                "reason": "Blocked by Research OS Safety Gate: Never stage raw sequencing/expression archives or secret files into Git (Instruction §8).",
            }
        for regex, reason in FORCE_ASK_CMD_PATTERNS:
            if regex.search(cmd):
                return {
                    "decision": "force_ask",
                    "reason": reason,
                }
        return {"decision": "allow"}

    if tool_name in ("write_to_file", "replace_file_content"):
        target = str(args.get("TargetFile") or "")
        normalized = target.replace("\\", "/")

        # 1. Never overwrite existing raw data files
        if "/data/raw/" in normalized and Path(target).exists():
            return {
                "decision": "deny",
                "reason": f"Blocked by Research OS Safety Gate: Raw data file {target} already exists and is immutable (Instruction §5 & §8).",
            }

        # 2. Prevent accidental leakage of private PhD confidential markers into public repos
        if any(marker in normalized for marker in PUBLIC_REPO_MARKERS) and not normalized.endswith("hook_guards.py"):
            content = str(args.get("CodeContent") or args.get("ReplacementContent") or "")
            if "CONFIDENTIAL_PHD_REGISTRY_PAYLOAD" in content:
                return {
                    "decision": "deny",
                    "reason": "Blocked by Research OS Safety Gate: Confidential PhD registry payloads must never be written into a public repository.",
                }

        return {"decision": "allow"}

    return {"decision": "allow"}


def main() -> int:
    raw = sys.stdin.read().strip()
    if not raw:
        sys.stdout.write("{}\n")
        return 0
    try:
        payload = json.loads(raw)
    except json.JSONDecodeError:
        sys.stdout.write("{}\n")
        return 0

    event = str(payload.get("hookEventName") or "")
    if event == "SessionStart":
        result = _handle_session_start(payload)
    elif event == "PreToolUse":
        result = _handle_pre_tool_use(payload)
    else:
        result = {}

    sys.stdout.write(json.dumps(result) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
