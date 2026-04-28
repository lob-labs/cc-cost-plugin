---
description: Show Claude Code session cost, cache hit rate, and tool-call distribution
argument-hint: [--top N] [--project DIR] [path/to/transcript.jsonl]
allowed-tools: Bash(python3:*)
---

## Context

Run cc-cost across local Claude Code transcripts.

Default behavior (no args): scans `~/.claude/projects/**/*.jsonl` and prints aggregate
cost, cache hit rate, and per-session totals.

Pricing assumes Claude Opus 4.7 unless the transcript records a different model.

## Your task

Run cc-cost with the user's arguments (passed via `$ARGUMENTS`, which may be empty)
and show the output. Do NOT add commentary — just run the command and surface the
report verbatim. If the user asked an interpretive question (e.g. "why is cost so
high?") run with `--top 3 --diagnose` instead.

```
!python3 ${CLAUDE_PLUGIN_ROOT}/scripts/cc-cost.py $ARGUMENTS
```
