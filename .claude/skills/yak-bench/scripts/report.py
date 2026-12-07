#!/usr/bin/env python3
"""Readable output of the puppet agent.

report.py turn <turn.jsonl> <model>   one turn as markdown: text, tool calls, skills, tokens and cost
report.py run <run-dir>               facts of a whole run: sessions, tokens, cost, skills, commits, artifacts
report.py metrics <bench-dir> [claude-transcript.jsonl]
                                      one row per run from the saved exports: time, turns, steps, tokens, cost;
                                      with a transcript, also the driver's (Claude Code) usage in each run's time window
report.py flows <bench-dir>           per run, the YesYak skills the work session used, in order, with the turn of first use
report.py budget <run-dir>            exit 1 when the cost of the turns so far reached the budget: budget_usd in run.json,
                                      else YAKBENCH_BUDGET_USD, else 10 $; 0 means no budget
report.py models <runs-dir>           score per run and a table per model, split by route and series, from the run files
                                      (bench/runs/*.md); the score is defined in the yak-bench skill ("Model scores")
"""
import json
import os
import re
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import models  # noqa: E402

TOKEN_KEYS = ("input", "output", "cache_read", "cache_write")
# Above every complete run so far (the most expensive cost about 7 $), below a run that runs away.
DEFAULT_BUDGET = 10.0


def parse(line):
    # A transcript can end with a line cut while it was written; skip it instead of failing the whole report.
    try:
        return json.loads(line) if line.startswith("{") else {}
    except json.JSONDecodeError:
        return {}


def events(path):
    for line in Path(path).read_text().splitlines():
        if line.startswith("{"):
            yield parse(line)


def summarize_claude(path):
    """The same facts from Claude Code's stream JSON. Its result event carries the whole turn's usage."""
    text, calls, skills, errors = [], [], [], []
    tokens = dict.fromkeys(TOKEN_KEYS, 0)
    for e in events(path):
        message = e.get("message") if isinstance(e.get("message"), dict) else {}
        content = message.get("content")
        if e["type"] == "assistant" and isinstance(content, list):
            for c in content:
                if c.get("type") == "text":
                    text.append(c["text"])
                elif c.get("type") == "tool_use":
                    args = c.get("input", {})
                    if c["name"] == "Skill":
                        skills.append(args.get("skill") or "?")
                    short = args.get("command") or args.get("file_path") or args.get("skill") or args.get("pattern") or args.get("description") or ""
                    calls.append(f"{c['name']}: {str(short)[:120]}")
        elif e["type"] == "user" and isinstance(content, list):
            errors += [str(c.get("content"))[:200] for c in content if c.get("type") == "tool_result" and c.get("is_error")]
        elif e["type"] == "result":
            u = e.get("usage", {})
            tokens = {"input": u.get("input_tokens", 0), "output": u.get("output_tokens", 0),
                      "cache_read": u.get("cache_read_input_tokens", 0), "cache_write": u.get("cache_creation_input_tokens", 0)}
            if e.get("is_error"):
                errors.append(str(e.get("result"))[:300])
    return text, calls, skills, errors, tokens


def summarize(path):
    first = next(events(path), {})
    if "session_id" in first:
        return summarize_claude(path)
    text, calls, skills, errors = [], [], [], []
    tokens = dict.fromkeys(TOKEN_KEYS, 0)
    for e in events(path):
        part = e.get("part", {})
        if e["type"] == "text":
            text.append(part.get("text", ""))
        elif e["type"] == "tool_use":
            state = part.get("state", {})
            args = state.get("input", {})
            if part.get("tool") == "skill":
                skills.append(args.get("name") or args.get("id") or "?")
            short = args.get("command") or args.get("filePath") or args.get("path") or args.get("name") or args.get("id") or args.get("pattern") or ""
            calls.append(f"{part.get('tool')}: {str(short)[:120]}")
            if state.get("status") == "error":
                errors.append(f"{part.get('tool')}: {str(state.get('error', ''))[:200]}")
        elif e["type"] == "step_finish":
            t = part.get("tokens", {})
            tokens["input"] += t.get("input", 0)
            tokens["output"] += t.get("output", 0) + t.get("reasoning", 0)
            tokens["cache_read"] += t.get("cache", {}).get("read", 0)
            tokens["cache_write"] += t.get("cache", {}).get("write", 0)
        elif e["type"] == "error":
            errors.append(json.dumps(e.get("error", e))[:300])
    return text, calls, skills, errors, tokens


def turn(path, model):
    text, calls, skills, errors, tokens = summarize(path)
    cost = models.cost_of(model, tokens, models.catalog())
    out = ["\n\n".join(t for t in text if t.strip()) or "(no text)", ""]
    if skills:
        out.append("Skills: " + ", ".join(skills))
    out.append(f"Tool calls: {len(calls)}")
    out += [f"  {c}" for c in calls[-15:]]
    out += [f"ERROR {e}" for e in errors]
    out.append("Tokens (approximate, the last step is missing): " + ", ".join(f"{k} {v}" for k, v in tokens.items()) + (f" · ≈ {cost:.4f} $" if cost is not None else ""))
    print("\n".join(out))


def session_metrics(exported, model, data):
    """Time, iterations, tokens and cost of one exported OpenCode session."""
    t = exported.get("info", {}).get("tokens") or {}
    tokens = {"input": t.get("input", 0), "output": t.get("output", 0) + t.get("reasoning", 0),
              "cache_read": t.get("cache", {}).get("read", 0), "cache_write": t.get("cache", {}).get("write", 0)}
    messages = exported.get("messages", [])
    steps = [m for m in messages if m.get("type") == "assistant"]
    span = exported.get("info", {}).get("time", {})
    # A session can switch models; price each step with its own model, the session model when a step does not say.
    cost = 0.0
    for m in steps:
        t, own = m.get("tokens") or {}, m.get("model") or {}
        used = {"input": t.get("input", 0), "output": t.get("output", 0) + t.get("reasoning", 0),
                "cache_read": t.get("cache", {}).get("read", 0), "cache_write": t.get("cache", {}).get("write", 0)}
        cost += models.cost_of(f"{own['providerID']}/{own['id']}" if own.get("id") else model, used, data) or 0
    return {
        "start": span.get("created", 0), "end": span.get("updated", 0),
        # Wall time includes the minutes the session waits for the human; agent time counts only model steps.
        "wall_s": (span.get("updated", 0) - span.get("created", 0)) / 1000,
        "agent_s": sum((m["time"].get("completed") or m["time"]["created"]) - m["time"]["created"] for m in steps) / 1000,
        "turns": sum(m.get("type") == "user" for m in messages), "steps": len(steps),
        "tokens": tokens, "cost": cost,
    }


def claude_transcript(repo, session_id):
    """Where Claude Code keeps a session: ~/.claude/projects/<working dir with every other character as ->/<id>.jsonl."""
    import re
    return Path.home() / ".claude" / "projects" / re.sub(r"[^A-Za-z0-9]", "-", str(Path(repo).resolve())) / f"{session_id}.jsonl"


def claude_session_metrics(transcript, run_dir, data):
    """session_metrics for a Claude Code transcript; the agent time comes from the turns' result events."""
    steps, tokens, cost = driver_usage(transcript, 0, float("inf"), data)
    entries = [parse(l) for l in Path(transcript).read_text().splitlines() if l.startswith("{")]
    times = [datetime.fromisoformat(e["timestamp"].replace("Z", "+00:00")).timestamp() * 1000 for e in entries if "timestamp" in e]
    turns = sum(e.get("type") == "user" and isinstance((e.get("message") or {}).get("content"), str) for e in entries)
    sid = Path(transcript).stem.removeprefix("session-")
    agent = sum(e.get("duration_ms", 0) for p in Path(run_dir, "turns").glob("*.jsonl") for e in events(p)
                if e.get("type") == "result" and e.get("session_id") == sid)
    return {"start": min(times), "end": max(times), "wall_s": (max(times) - min(times)) / 1000, "agent_s": agent / 1000,
            "turns": turns, "steps": steps, "tokens": tokens, "cost": cost}


def driver_usage(transcript, start_ms, end_ms, data):
    """Steps, tokens and cost of the Claude Code session that drove the run, and its subagents, between two times.
    Each API message counts once, priced with its own model."""
    seen, tokens, cost = set(), dict.fromkeys(TOKEN_KEYS, 0), 0.0
    transcript = Path(transcript)
    for f in [transcript, *transcript.with_suffix("").glob("subagents/*.jsonl")]:
        for line in f.read_text().splitlines():
            e = parse(line)
            msg = e.get("message") or {}
            if e.get("type") != "assistant" or msg.get("id") in seen or not msg.get("usage"):
                continue
            at = datetime.fromisoformat(e["timestamp"].replace("Z", "+00:00")).timestamp() * 1000
            if not start_ms <= at <= end_ms:
                continue
            seen.add(msg["id"])
            u = msg["usage"]
            used = {"input": u.get("input_tokens", 0), "output": u.get("output_tokens", 0),
                    "cache_read": u.get("cache_read_input_tokens", 0), "cache_write": u.get("cache_creation_input_tokens", 0)}
            for k in TOKEN_KEYS:
                tokens[k] += used[k]
            cost += models.cost_of(f"anthropic/{msg.get('model')}", used, data) or 0
    return len(seen), tokens, cost


def minutes(seconds):
    return f"{seconds / 60:.0f} min"


def metrics(bench_dir, transcript=None):
    data = models.catalog()
    head = "| Run | Model | Turns | Steps | Wall | Agent | Input | Output | Cache read | Cost $ |"
    if transcript:
        head += " Driver steps | Driver tokens (out) | Driver $ |"
    print(head + "\n|" + " --- |" * (head.count("|") - 1))
    for run_dir in sorted(Path(bench_dir).glob("[0-9]*")):
        meta_path = run_dir / "run.json"
        if not meta_path.exists():
            continue
        meta = json.loads(meta_path.read_text())
        rows = []
        for session in meta["sessions"]:
            if session.get("harness") == "claude":
                path = run_dir / f"session-{session['id']}.jsonl"
                if path.exists():
                    rows.append(claude_session_metrics(path, run_dir, data))
                continue
            path = run_dir / f"session-{session['id']}.json"
            if path.exists() and path.stat().st_size:
                rows.append(session_metrics(json.loads(path.read_text()), session["model"], data))
        if not rows:
            continue
        total = lambda k: sum(r[k] for r in rows)
        tok = lambda k: sum(r["tokens"][k] for r in rows)
        line = (f"| {meta['run_id']} | {meta['model']} | {total('turns')} | {total('steps')} | {minutes(total('wall_s'))} | "
                f"{minutes(total('agent_s'))} | {tok('input')} | {tok('output')} | {tok('cache_read')} | {total('cost'):.2f} |")
        if transcript:
            n, used, cost = driver_usage(transcript, min(r["start"] for r in rows), max(r["end"] for r in rows), data)
            line += f" {n} | {sum(used.values())} ({used['output']}) | {cost:.2f} |"
        print(line)


def skill_uses(path, skills):
    """(skill, how) for every skill the events of one turn load: the skill tool, or a read of its SKILL.md."""
    for e in events(path):
        found = []
        if e.get("type") == "tool_use":
            p = e["part"]
            args = p.get("state", {}).get("input", {})
            if p.get("tool") == "skill":
                found.append((args.get("name") or args.get("id"), "tool"))
            found += [(m, "read") for m in re.findall(r"skills/([a-z-]+)/SKILL\.md", str(args.get("filePath") or args.get("path") or args.get("command") or ""))]
        elif e.get("type") == "assistant" and isinstance(e.get("message"), dict) and isinstance(e["message"].get("content"), list):
            for c in e["message"]["content"]:
                if c.get("type") == "tool_use":
                    args = c.get("input", {})
                    if c["name"] == "Skill":
                        found.append((args.get("skill"), "tool"))
                    found += [(m, "read") for m in re.findall(r"skills/([a-z-]+)/SKILL\.md", str(args.get("file_path") or args.get("command") or ""))]
        yield from ((name, how) for name, how in found if name in skills)


def flows(bench_dir):
    skills = set(p.name for p in (Path(__file__).resolve().parents[4] / "skills").iterdir())
    for run_dir in sorted(Path(bench_dir).glob("[0-9]*")):
        meta_path = run_dir / "run.json"
        if not meta_path.exists():
            continue
        meta = json.loads(meta_path.read_text())
        # The first session of a run with several is the isolation probe.
        work = {s["first_turn"] for s in meta["sessions"][1:]} or {1}
        start = min(work)
        seen = {}
        for path in sorted((run_dir / "turns").glob("*.jsonl")):
            if not path.stem.isdigit():  # a killed turn kept aside, for example 08-killed
                continue
            n = int(path.stem)
            if n < start:
                continue
            for name, how in skill_uses(path, skills):
                seen.setdefault(name, f"{name}{'*' if how == 'read' else ''} ({n})")
        print(f"| {meta['run_id']} | {' → '.join(seen.values()) or 'none'} |")


def git(repo, *args):
    return subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True).stdout.strip()


def run(run_dir):
    run_dir = Path(run_dir)
    meta = json.loads((run_dir / "run.json").read_text())
    data = models.catalog()
    skills, calls, errors = [], 0, []
    for path in sorted((run_dir / "turns").glob("*.jsonl")):
        _, c, s, e, _ = summarize(path)
        calls += len(c)
        skills += s
        errors += [f"{path.stem}: {x}" for x in e]
    repo = run_dir / "repo"
    # The JSON stream drops the token count of a turn's last step; the session export has all of them.
    total, cost, wall, agent, steps = dict.fromkeys(TOKEN_KEYS, 0), 0.0, 0.0, 0.0, 0
    for session in meta["sessions"]:
        if session.get("harness") == "claude":
            source = claude_transcript(repo, session["id"])
            target = run_dir / f"session-{session['id']}.jsonl"
            if source.exists():  # after archive.sh the clone has moved; keep the copy saved before
                target.write_text(source.read_text())
            elif not target.exists():
                target.write_text("")
            if source.with_suffix("").is_dir():  # the puppet's subagents
                shutil.copytree(source.with_suffix(""), target.with_suffix(""), dirs_exist_ok=True)
            m = claude_session_metrics(target, run_dir, data) if target.stat().st_size else None
            if m:
                for k in TOKEN_KEYS:
                    total[k] += m["tokens"][k]
                cost += m["cost"]
                wall += m["wall_s"]
                agent += m["agent_s"]
                steps += m["steps"]
            continue
        # A pipe cuts the export of a long session; a file keeps it whole, and it stays as the transcript of the run.
        target = run_dir / f"session-{session['id']}.json"
        with target.open("w") as out:
            subprocess.run(["opencode", "session", "export", session["id"]], cwd=repo, stdout=out, stderr=subprocess.DEVNULL)
        m = session_metrics(json.loads(target.read_text() or "{}"), session["model"], data)
        for k in TOKEN_KEYS:
            total[k] += m["tokens"][k]
        cost += m["cost"]
        wall += m["wall_s"]
        agent += m["agent_s"]
        steps += m["steps"]
    artifacts = sorted(str(p.relative_to(repo)) for pattern in (".scratchpad/*/*", "docs/**/*.md", "AGENTS.md", ".agents/yesyak.json") for p in repo.glob(pattern))
    print(f"# Run {meta['run_id']}\n")
    print(f"- Source: {meta['source']} @ {meta['ref'][:9]}")
    print(f"- YesYak: {meta['yesyak']} · model: {meta['model']} · turns: {meta['turns']}")
    print("- Sessions: " + ", ".join(f"`{s['id']}` ({s['model']}, from turn {s['first_turn']})" for s in meta["sessions"]))
    print(f"- Tokens: " + ", ".join(f"{k} {v}" for k, v in total.items()) + f" · ≈ {cost:.4f} $ (models.dev prices)")
    print(f"- Time: {minutes(wall)} wall, {minutes(agent)} of agent work · model steps: {steps}")
    print(f"- Tool calls: {calls} · errors: {len(errors)}")
    print(f"- Branch: {git(repo, 'branch', '--show-current')}")
    print("- Skills loaded, in order: " + (" → ".join(skills) or "none"))
    print("\n## Commits\n\n```text\n" + git(repo, "log", "--oneline", f"{meta['ref']}..HEAD", "--all") + "\n```")
    print("\n## Artifacts\n\n" + "\n".join(f"- `{a}`" for a in artifacts))
    if errors:
        print("\n## Tool errors\n\n" + "\n".join(f"- {e}" for e in errors))


def budget(run_dir):
    """Stop a run before a new turn when its turns cost the budget. The agents price each step with its own model."""
    run_dir = Path(run_dir)
    meta = json.loads((run_dir / "run.json").read_text())
    limit = float(meta.get("budget_usd", os.environ.get("YAKBENCH_BUDGET_USD", DEFAULT_BUDGET)))
    sessions = sorted(meta["sessions"], key=lambda s: s["first_turn"])
    data, spent, claude = models.catalog(), 0.0, {}
    for path in (run_dir / "turns").glob("*.jsonl"):
        if not path.stem.isdigit():
            continue
        # turn.sh records the model of each turn; older runs have only the model of each session.
        model = meta.get("turn_models", {}).get(str(int(path.stem))) or next(
            (s["model"] for s in reversed(sessions) if s["first_turn"] <= int(path.stem)), meta["model"])
        for e in events(path):
            if e.get("type") == "step_finish":
                t = e["part"].get("tokens") or {}
                used = {"input": t.get("input", 0), "output": t.get("output", 0) + t.get("reasoning", 0),
                        "cache_read": t.get("cache", {}).get("read", 0), "cache_write": t.get("cache", {}).get("write", 0)}
                # shortcut: the OpenCode stream drops the last step of a turn, so this is a little under the real cost.
                spent += models.cost_of(model, used, data) or e["part"].get("cost") or 0
            elif e.get("type") == "result" and "total_cost_usd" in e:
                # Claude Code gives the cost of the whole session so far; keep the highest per session.
                claude[e["session_id"]] = max(claude.get(e["session_id"], 0), e["total_cost_usd"])
    spent += sum(claude.values())
    if limit and spent >= limit:
        sys.exit(f"budget reached: {spent:.2f} $ of {limit:.2f} $ for {meta['run_id']}; raise budget_usd in run.json only when the user asks")
    print(f"budget: {spent:.2f} $ of {limit:.2f} $" if limit else f"budget: {spent:.2f} $, no limit")


# Model scores. The weights are in the yak-bench skill; keep the two the same.
AUTOPILOT_FROM = 23  # the autopilot series starts with run 0023
MIN_RUNS = 3         # fewer runs of one model on one route: "not enough runs", not ranked
PENALTY = {"nudges": 1, "corrections": 2, "rescues": 4, "missed": 3, "skipped": 1}


def count(pattern, text):
    match = re.search(pattern, text)
    return int(match.group(1)) if match else 0


def reach(text):
    """Share of the steps of the route that the run reached: from the table with a Reached column, else from the result."""
    for table in re.findall(r"^## [^\n]*(?:Phases|route)[^\n]*\n+((?:\|.*\n?)+)", text, re.M | re.I):
        rows = [[c.strip() for c in row.strip("|").split("|")] for row in table.strip().splitlines()]
        if "Reached" not in rows[0]:
            continue
        column = rows[0].index("Reached")
        cells = [r[column].lower() for r in rows[2:] if len(r) > column]
        if cells:
            return sum(1 if c.startswith("yes") else 0 if c.startswith("no") else 0.5 for c in cells) / len(cells)
    result = re.search(r"^- Result: (.*)$", text, re.M)
    result = result.group(1).lower() if result else ""
    if re.search(r"never started|process was skipped|no process", result):
        return 0.0
    if re.search(r"all phases|every phase|route complete|completed", result):
        return 1.0
    return None


def run_score(path):
    text = path.read_text(encoding="utf-8")
    model = re.search(r"model: (\S+?)(?: ·|$)", text, re.M)
    if not model:
        return None
    number = int(path.name[:4])
    used = set(re.findall(r"\(([^,()]+), from turn", text)) | {model.group(1)}
    excluded = re.search(r"^- Score: excluded, (.*)$", text, re.M)
    if excluded:
        excluded = excluded.group(1)
    elif len(used) > 1:
        excluded = "more than one model in the run"
    branch = re.search(r"^- Branch: `?(\S+?)`?$", text, re.M)
    result = re.search(r"^- Result[^:]*: (.*)$", text, re.M)
    interventions = re.search(r"^- Interventions: (.*)$", text, re.M)
    interventions = interventions.group(1) if interventions else ""
    cost = re.search(r"≈ ([\d.]+) \$", text)
    facts = {
        "run": path.stem, "model": model.group(1).split("/")[-1], "reach": reach(text),
        "route": "bug" if (branch and branch.group(1).startswith("fix/")) or (result and re.search(r"fix route|bug route", result.group(1)))
        else "feature",
        "series": "autopilot" if number >= AUTOPILOT_FROM else "process",
        "nudges": count(r"(\d+) nudges?", interventions), "corrections": count(r"(\d+) corrections?", interventions),
        "rescues": count(r"(\d+) rescues?", interventions), "missed": count(r"\| Missed gates[^|]*\| (\d+)", text),
        "skipped": count(r"\| Skills planned but not loaded \| (\d+)", text),
        "cost": float(cost.group(1)) if cost else None,
    }
    if excluded:
        facts["excluded"] = excluded
    elif facts["reach"] is not None:
        facts["score"] = max(0, round(100 * facts["reach"] - 5 * sum(w * facts[k] for k, w in PENALTY.items())))
    return facts


def mean(values):
    values = [v for v in values if v is not None]
    return sum(values) / len(values) if values else None


def retired_models():
    """Model names that every provider on models.dev marks as deprecated; empty when the catalog cannot be read."""
    try:
        data = models.catalog()
    except OSError:
        return set()
    status = {}
    for entry in data.values():
        for name, m in entry.get("models", {}).items():
            status.setdefault(name.split("/")[-1], set()).add(m.get("status") == "deprecated")
    return {name for name, flags in status.items() if flags == {True}}


def models_table(runs_dir):
    retired = retired_models()
    runs = [r for r in (run_score(p) for p in sorted(Path(runs_dir).glob("[0-9][0-9][0-9][0-9]-*.md"))) if r]
    print("## Score per run\n")
    print("| Run | Model | Route | Series | Reach | Nudges / corrections / rescues | Missed gates | Skipped skills | Score | Cost $ |")
    print("| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |")
    for r in runs:
        reached = "—" if r["reach"] is None else f"{r['reach']:.0%}"
        cost = "—" if r["cost"] is None else f"{r['cost']:.2f}"
        print(f"| {r['run']} | {r['model']} | {r['route']} | {r['series']} | {reached} | {r['nudges']} / {r['corrections']} / {r['rescues']} "
              f"| {r['missed']} | {r['skipped']} | {r.get('score', 'not scored: ' + r.get('excluded', 'no Reached table and no clear result'))} | {cost} |")
    groups = {}
    for r in runs:
        if "score" in r:
            for key in ((r["model"], r["route"], "all"), (r["model"], r["route"], r["series"])):
                groups.setdefault(key, []).append(r)
    print("\n## By model\n")
    print("| Model | Route | Series | Runs | Mean score | Mean cost $ | Score per $ | Rank |")
    print("| --- | --- | --- | --- | --- | --- | --- | --- |")
    ranked = []
    for (model, route, series), group in sorted(groups.items(), key=lambda g: (g[0][1], -mean([r["score"] for r in g[1]]))):
        score, cost = mean([r["score"] for r in group]), mean([r["cost"] for r in group])
        value = score / cost if cost else None
        rank = "retired" if model in retired else "ranked" if len(group) >= MIN_RUNS else "not enough runs"
        if series == "all" and len(group) >= MIN_RUNS and model not in retired:
            ranked.append((model, route, score, cost, value, [r["run"][:4] for r in group]))
        name = f"{model} (retired)" if model in retired else model
        print(f"| {name} | {route} | {series} | {len(group)} | {score:.0f} | {'—' if cost is None else f'{cost:.2f}'} "
              f"| {'—' if value is None else f'{value:.0f}'} | {rank} |")
    print("\n## Recommended\n")
    for route in ("feature", "bug"):
        options = [r for r in ranked if r[1] == route]
        if not options:
            print(f"- {route}: no model has {MIN_RUNS} scored runs yet")
            continue
        best = max(options, key=lambda r: r[2])
        print(f"- {route}, best result: {best[0]} (mean score {best[2]:.0f}; runs {', '.join(best[5])})")
        good = [r for r in options if r[2] >= 70 and r[4]]
        if good:
            value = max(good, key=lambda r: r[4])
            print(f"- {route}, best value (mean score 70 or more): {value[0]} ({value[4]:.0f} points per $; runs {', '.join(value[5])})")
        for r in options:
            if r[2] < 50:
                print(f"- {route}, avoid: {r[0]} (mean score {r[2]:.0f}; runs {', '.join(r[5])})")


if __name__ == "__main__":
    {"turn": lambda: turn(sys.argv[2], sys.argv[3]), "run": lambda: run(sys.argv[2]),
     "metrics": lambda: metrics(sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else None),
     "flows": lambda: flows(sys.argv[2]), "budget": lambda: budget(sys.argv[2]),
     "models": lambda: models_table(sys.argv[2])}.get(
        sys.argv[1] if len(sys.argv) > 1 else "", lambda: sys.exit(__doc__))()
