#!/usr/bin/env python3
"""Count how the deck was built, and export the times for the build figure.

Usage:
    ./scripts/build-timeline-data.py SESSION.jsonl

Reads a Claude Code session log, its subagent logs in the folder of the
same name, and this repository's git history. Writes
notes/build-timeline.csv and prints the counts for the build slide.

Only messages I typed count. Subagent hand-backs, teammate messages,
attached images, skill loads and usage-limit notices are left out. Cost
is the token usage in the logs at API list prices per million tokens.
"""

import glob
import json
import re
import subprocess
import sys

NOT_MINE = ("[Image", "Another Claude session", "Base directory for this skill",
            "This session is being continued", "Your claude.ai usage limit")
MID_TURN = re.compile(r"The user sent a new message while you were working:"
                      r"\\n(.*?)\\n\\nThis is how")
# Input, output, cache read, 5 minute and 1 hour cache writes, $ per 1M.
PRICES = {"claude-opus-5-5": (4, 20, 0.20, 5, 8),
          "claude-haiku-5-5": (0.10, 0.50, 0.01, 0.125, 0.20)}


def my_messages(path):
    seen = set()
    for line in open(path):
        r = json.loads(line)
        ts = r.get("timestamp")
        if r.get("type") == "assistant" or not ts:
            continue
        texts = []
        c = r.get("message", {}).get("content") if r.get("type") == "user" \
            else None
        if isinstance(c, str) and not c.startswith("<"):
            texts.append(c)
        if isinstance(c, list) and not any(
                b.get("type") == "tool_result" for b in c):
            texts += [b["text"] for b in c if b.get("type") == "text"
                      and not b["text"].startswith("<")]
        for m in MID_TURN.findall(json.dumps(r)):
            if m not in seen:
                seen.add(m)
                texts.append(json.loads('"' + m + '"'))
        for t in texts:
            if not t.startswith(NOT_MINE):
                yield ts[:19]


def usage(path):
    """Tool calls and cost at API prices for one log."""
    calls, turns = 0, {}
    for line in open(path):
        r = json.loads(line)
        m = r.get("message", {})
        if r.get("type") != "assistant" or m.get("model") not in PRICES:
            continue
        calls += sum(b.get("type") == "tool_use" for b in m["content"])
        turns[m["id"]] = (m["model"], m["usage"])
    cost = 0
    for model, u in turns.values():
        p = PRICES[model]
        cw = u.get("cache_creation") or {}
        cost += (u["input_tokens"] * p[0] + u["output_tokens"] * p[1]
                 + u["cache_read_input_tokens"] * p[2]
                 + cw.get("ephemeral_5m_input_tokens", 0) * p[3]
                 + cw.get("ephemeral_1h_input_tokens", 0) * p[4]) / 1e6
    return calls, cost


session = sys.argv[1]
rows = [(t, "message") for t in my_messages(session)]
log = subprocess.run(["git", "log", "--format=%cI"], capture_output=True,
                     text=True, check=True).stdout.split()
rows += [(t[:19], "commit") for t in log]
rows.sort()
with open("notes/build-timeline.csv", "w") as f:
    f.write("time_utc,event\n")
    f.writelines(f"{t},{k}\n" for t, k in rows)

subagents = sorted(glob.glob(session.removesuffix(".jsonl")
                             + "/subagents/*.jsonl"))
lead_calls, cost = usage(session)
calls = lead_calls
for s in subagents:
    c, d = usage(s)
    calls += c
    cost += d
mine = [t for t, k in rows if k == "message"]
print(f"{len(mine)} messages, {len(rows) - len(mine)} commits")
print(f"messages from {mine[0]} to {mine[-1]} UTC")
print(f"{calls} tool calls ({lead_calls} by the lead), "
      f"{len(subagents)} subagents")
print(f"${cost:.0f} at API prices")
