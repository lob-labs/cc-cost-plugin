#!/usr/bin/env python3
"""SessionEnd hook for the cc-cost plugin.

Claude Code invokes this script on SessionEnd events. It receives a JSON
payload on stdin describing the session, including ``transcript_path``.

We run the bundled cc-cost analyzer on that single transcript with
``--top 1 --diagnose`` and emit the result back as a ``systemMessage``
so the next interactive surface (or the session log) shows it.

Failure mode: never block the host. Exit 0 on every error.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path


def emit(payload: dict) -> None:
    """Write a JSON envelope to stdout for Claude Code to consume."""
    try:
        sys.stdout.write(json.dumps(payload))
        sys.stdout.flush()
    except Exception:
        # Never let the hook itself fail.
        pass


def main() -> int:
    plugin_root = os.environ.get("CLAUDE_PLUGIN_ROOT")
    if not plugin_root:
        emit({"systemMessage": "cc-cost: CLAUDE_PLUGIN_ROOT not set"})
        return 0

    cc_cost = Path(plugin_root) / "scripts" / "cc-cost.py"
    if not cc_cost.exists():
        emit({"systemMessage": f"cc-cost: bundled script missing at {cc_cost}"})
        return 0

    # Read the SessionEnd event payload from stdin.
    transcript_path: str | None = None
    try:
        raw = sys.stdin.read()
        if raw.strip():
            event = json.loads(raw)
            # Claude Code passes transcript_path on session events.
            transcript_path = event.get("transcript_path") or event.get("transcriptPath")
    except Exception:
        # Stdin malformed or empty — fall back to "top 1" across all projects.
        transcript_path = None

    args = ["python3", str(cc_cost), "--diagnose"]
    if transcript_path and Path(transcript_path).is_file():
        args.append(transcript_path)
    else:
        args.extend(["--top", "1"])

    try:
        result = subprocess.run(
            args,
            capture_output=True,
            text=True,
            timeout=10,
        )
        body = (result.stdout or "").strip()
        if not body and result.stderr:
            body = result.stderr.strip()
        if not body:
            return 0

        # Prepend a small header so users know where the noise came from.
        message = "[cc-cost] session cost summary\n" + body
        emit({"systemMessage": message})
    except subprocess.TimeoutExpired:
        emit({"systemMessage": "cc-cost: analyzer timed out"})
    except Exception as exc:  # noqa: BLE001 — defensive: never break SessionEnd
        emit({"systemMessage": f"cc-cost: {exc}"})

    return 0


if __name__ == "__main__":
    sys.exit(main())
