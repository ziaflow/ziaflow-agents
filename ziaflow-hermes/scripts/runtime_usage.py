#!/usr/bin/env python3
"""Aggregate local Ziaflow Hermes runtime telemetry JSONL."""

from __future__ import annotations

import argparse
import json
import sys
from collections import defaultdict
from pathlib import Path
from typing import Any, Iterable

SCHEMA = "ziaflow.runtime_telemetry"
TOKEN_FIELDS = ("input_tokens", "output_tokens", "cache_read_tokens", "cache_write_tokens", "reasoning_tokens")


def _jsonl_files(inputs: Iterable[Path]) -> list[Path]:
    files: set[Path] = set()
    for item in inputs:
        if item.is_file() and item.suffix == ".jsonl":
            files.add(item)
        elif item.is_dir():
            files.update(item.rglob("*.jsonl"))
    return sorted(files)


def _new_group() -> dict[str, Any]:
    return {
        "request_count": 0,
        "success_count": 0,
        "failure_count": 0,
        "usage_sums": {field: 0 for field in TOKEN_FIELDS},
        "usage_coverage": {field: 0 for field in TOKEN_FIELDS},
    }


def build_report(input_dirs: Iterable[str | Path]) -> dict[str, Any]:
    files = _jsonl_files(Path(value) for value in input_dirs)
    diagnostics = {
        "files_seen": len(files),
        "lines_seen": 0,
        "valid_records": 0,
        "malformed_lines": 0,
        "truncated_lines": 0,
        "unreadable_files": 0,
        "invalid_records": 0,
        "duplicate_terminal_records": 0,
    }
    groups: dict[tuple[Any, ...], dict[str, Any]] = defaultdict(_new_group)
    seen_terminal: set[str] = set()
    skill_counts: dict[tuple[Any, ...], int] = defaultdict(int)

    for path in files:
        try:
            handle = path.open("rb")
        except OSError:
            diagnostics["unreadable_files"] += 1
            continue
        with handle:
            for raw_line in handle:
                diagnostics["lines_seen"] += 1
                if not raw_line.endswith(b"\n"):
                    diagnostics["truncated_lines"] += 1
                try:
                    record = json.loads(raw_line)
                except (UnicodeDecodeError, json.JSONDecodeError):
                    diagnostics["malformed_lines"] += 1
                    continue
                if not isinstance(record, dict) or record.get("schema") != SCHEMA or record.get("schema_version") != 1:
                    diagnostics["invalid_records"] += 1
                    continue
                diagnostics["valid_records"] += 1
                if record.get("record_type") == "skill.lifecycle":
                    skill_counts[(record.get("profile"), record.get("action"), record.get("load_kind"))] += 1
                    continue
                if record.get("record_type") != "inference.completed":
                    continue
                request_id = record.get("api_request_id")
                if not isinstance(request_id, str) or not request_id:
                    diagnostics["invalid_records"] += 1
                    continue
                if request_id in seen_terminal:
                    diagnostics["duplicate_terminal_records"] += 1
                    continue
                seen_terminal.add(request_id)
                key = (
                    record.get("profile"),
                    record.get("session_id"),
                    record.get("provider"),
                    record.get("model"),
                    record.get("attempt_kind"),
                    record.get("aux_task"),
                )
                group = groups[key]
                group["request_count"] += 1
                outcome = record.get("outcome")
                if outcome == "success":
                    group["success_count"] += 1
                elif outcome == "failure":
                    group["failure_count"] += 1
                usage = record.get("usage")
                if isinstance(usage, dict):
                    for field in TOKEN_FIELDS:
                        value = usage.get(field)
                        if isinstance(value, int) and not isinstance(value, bool) and value >= 0:
                            group["usage_sums"][field] += value
                            group["usage_coverage"][field] += 1

    rendered_groups = []
    for key, values in sorted(groups.items(), key=lambda item: tuple("" if value is None else str(value) for value in item[0])):
        profile, session, provider, model, attempt_kind, aux_task = key
        rendered_groups.append({
            "profile": profile,
            "session_id": session,
            "provider": provider,
            "model": model,
            "attempt_kind": attempt_kind,
            "aux_task": aux_task,
            **values,
        })
    rendered_skills = [
        {"profile": key[0], "action": key[1], "load_kind": key[2], "count": count}
        for key, count in sorted(skill_counts.items(), key=lambda item: tuple("" if value is None else str(value) for value in item[0]))
    ]
    return {
        "schema": "ziaflow.runtime_usage_report",
        "schema_version": 1,
        "diagnostics": diagnostics,
        "compression": {
            "availability": "unavailable",
            "reason": "installed Hermes exposes no plugin compression lifecycle hook",
        },
        "groups": rendered_groups,
        "skills": rendered_skills,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input_dirs", nargs="+", help="Telemetry directory or JSONL file(s)")
    parser.add_argument("--output", type=Path, help="Write JSON here instead of stdout")
    args = parser.parse_args(argv)
    payload = json.dumps(build_report(args.input_dirs), indent=2, sort_keys=True) + "\n"
    if args.output:
        args.output.write_text(payload, encoding="utf-8")
    else:
        sys.stdout.write(payload)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
