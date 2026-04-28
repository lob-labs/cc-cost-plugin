---
description: Diagnose the most expensive Claude Code session(s) with prioritized recommendations
argument-hint: [--top N (default 1)] [path/to/transcript.jsonl]
allowed-tools: Bash(python3:*)
---

## Context

Surface concrete, actionable cost-reduction recommendations for the most expensive
session(s) in `~/.claude/projects/`. Equivalent to `cc-cost --top N --diagnose`.

Recommendations focus on:
- Prompt cache hit rate (load-bearing — sub-30% means ~10x overspend on input)
- Output verbosity (output tokens cost 5x input)
- Tool-call patterns (Bash-heavy sessions re-pay the prompt each call)
- Single-turn cost spikes (one giant tool result blowing up context)

## Your task

Run cc-cost with `--diagnose` and either the user's `$ARGUMENTS` or `--top 1` if no
args were given. Print the report verbatim — the recommendations are already
ranked. Do not paraphrase.

```
!python3 ${CLAUDE_PLUGIN_ROOT}/scripts/cc-cost.py --diagnose ${ARGUMENTS:---top 1}
```
