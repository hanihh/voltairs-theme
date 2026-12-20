#!/usr/bin/env python3
"""Runs the benchmark matrix with headless Claude Code (`claude -p`).

Each run gets a clean working folder (task fixture + only the skill under test)
and a clean HOME (no user skills, plugins, memory or MCP servers).
Usage:
  python3 runner/run.py --round A [--concurrency 6] [--only t1] [--dry]
"""
import argparse, json, os, shutil, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

BENCH = Path(__file__).resolve().parent.parent
RUNS = Path(os.environ.get("BENCH_RUNS", "/tmp/claude-0/s/433979866656/scratchpad/bench-runs"))
VENDOR = BENCH / "skills" / "vendor"
MODELS = ["haiku", "sonnet", "opus"]
TASKS = ["t1-dashboard", "t2-feature", "t3-bugfix", "t4-review", "t5-hard-parser"]
SKILLS = {"none": None, "uiux": "uiux", "impeccable": "impeccable", "superpowers": "superpowers"}
TIMEOUT_S = 40 * 60
# The treatment is "skill installed + told to use it" (the pilot showed Haiku ignores an installed skill otherwise).
SKILL_HINT = {
    "uiux": "Before you start, invoke the `ui-ux-pro-max` skill with the Skill tool and follow its instructions.",
    "impeccable": "Before you start, invoke the `impeccable` skill with the Skill tool and follow its instructions.",
    "superpowers": ("Before you start, invoke the `using-superpowers` skill with the Skill tool, then invoke the "
                    "superpowers skills that apply to this task and follow their instructions."),
}
BUDGET_USD = "6"


def matrix(round_name):
    runs = []
    if round_name == "A":  # model x skill, medium effort, 3 reps
        for rep in (1, 2, 3):
            for task in TASKS:
                skills = ["none", "uiux", "impeccable", "superpowers"] if task.startswith("t1") else ["none", "superpowers"]
                for model in MODELS:
                    for skill in skills:
                        runs.append(dict(task=task, model=model, skill=skill, effort="medium", rep=rep))
    elif round_name == "B":  # effort sweep on objective tasks, no skill, 2 reps
        for rep in (1, 2):
            for task in TASKS[1:]:
                for model in MODELS:
                    for effort in ("low", "high"):
                        runs.append(dict(task=task, model=model, skill="none", effort=effort, rep=rep))
    elif round_name == "C":  # outcome-based dashboard (no widgets named), model x skill, 3 reps
        for rep in (1, 2, 3):
            for model in MODELS:
                for skill in SKILLS:
                    runs.append(dict(task="t6-dashboard-outcome", model=model, skill=skill, effort="medium", rep=rep))
    for r in runs:
        r["id"] = f"{r['task']}__{r['model']}__{r['skill']}__{r['effort']}__r{r['rep']}"
    return runs


def prepare(run):
    d = RUNS / run["id"]
    if d.exists():
        shutil.rmtree(d)
    work, home = d / "work", d / "home"
    shutil.copytree(BENCH / "tasks" / run["task"] / "fixture", work)
    home.mkdir(parents=True)
    if SKILLS[run["skill"]]:
        shutil.copytree(VENDOR / SKILLS[run["skill"]], work / ".claude" / "skills")
    if run["task"].startswith("t6"):
        # Round C: Bash runs inside the Claude Code OS sandbox (bubblewrap): writes only in the run folder, no network.
        # So every Bash command is allowed. The allow-list approach blocked normal commands (multi-line python with a
        # comment, `which`, `echo`) and some runs stopped at the first denial; that measured my harness, not the model.
        (work / ".claude").mkdir(exist_ok=True)
        (work / ".claude" / "settings.json").write_text(json.dumps(
            {"sandbox": {"enabled": True, "autoAllowBashIfSandboxed": True, "allowUnsandboxedCommands": False}}))
    subprocess.run(["git", "init", "-q"], cwd=work, check=True)
    subprocess.run(["git", "-c", "user.email=b@b", "-c", "user.name=bench", "add", "-A"], cwd=work, check=True)
    subprocess.run(["git", "-c", "user.email=b@b", "-c", "user.name=bench", "commit", "-qm", "fixture"], cwd=work, check=True)
    return d


def parse_stream(path):
    result, tools, skills_used, skill_reads = None, {}, [], 0
    for line in path.read_text(errors="replace").splitlines():
        try:
            ev = json.loads(line)
        except json.JSONDecodeError:
            continue
        if ev.get("type") == "result":
            result = ev
        if ev.get("type") == "assistant":
            for c in ev.get("message", {}).get("content", []) or []:
                if c.get("type") == "tool_use":
                    tools[c["name"]] = tools.get(c["name"], 0) + 1
                    if c["name"] == "Skill":
                        skills_used.append(c.get("input", {}).get("skill"))
                    if c["name"] == "Read" and "/.claude/skills/" in str(c.get("input", {}).get("file_path", "")):
                        skill_reads += 1
    return result, tools, skills_used, skill_reads


COMMON_TOOLS = ["Read", "Write", "Edit", "Glob", "Grep", "Skill", "TodoWrite", "Agent",
                "Bash(ls:*)", "Bash(cat:*)", "Bash(head:*)", "Bash(wc:*)", "Bash(mkdir:*)",
                "Bash(git status:*)", "Bash(git diff:*)", "Bash(git log:*)"]
TASK_TOOLS = {
    "t1-dashboard": ["Bash(python3:*)", "Bash(node:*)"],
    "t6-dashboard-outcome": ["Bash(python3:*)", "Bash(node:*)"],  # Bash is sandboxed and auto-allowed in round C
    "t2-feature": ["Bash(npm test:*)", "Bash(npm run test:*)", "Bash(node:*)"],
    "t3-bugfix": ["Bash(python3:*)", "Bash(pytest:*)", "Bash(python:*)"],
    "t4-review": ["Bash(node:*)", "Bash(python3:*)"],
    "t5-hard-parser": ["Bash(python3:*)", "Bash(pytest:*)", "Bash(python:*)"],
}


def allowed_tools(task):
    """Least privilege: file tools in the run folder plus the commands the task needs."""
    return COMMON_TOOLS + TASK_TOOLS[task]


def execute(run):
    d = prepare(run)
    prompt = (BENCH / "tasks" / run["task"] / "prompt.md").read_text()
    if run["skill"] in SKILL_HINT:
        prompt += "\n" + SKILL_HINT[run["skill"]] + "\n"
    cmd = ["claude", "-p", prompt, "--model", run["model"], "--effort", run["effort"],
           "--setting-sources", "project", "--strict-mcp-config",
           "--disallowedTools", "Skill(dataviz)",
           "--permission-mode", "dontAsk", "--allowedTools", *allowed_tools(run["task"]),
           "--max-budget-usd", BUDGET_USD,
           "--output-format", "stream-json", "--verbose"]
    env = dict(os.environ, HOME=str(d / "home"))
    env.pop("CLAUDE_EFFORT", None)
    if run["task"].startswith("t6"):
        # Clean environment: no inherited session variables (they told runs about a shared temp folder),
        # and a private temp folder per run that the run may write to.
        # Short path: the sandbox makes Unix sockets in TMPDIR, and socket paths must be < 108 characters.
        import hashlib
        tmp = Path("/tmp/bx") / hashlib.sha1(run["id"].encode()).hexdigest()[:8]
        shutil.rmtree(tmp, ignore_errors=True); tmp.mkdir(parents=True)
        keep = ["PATH", "LANG", "TERM", "HTTPS_PROXY", "https_proxy", "NO_PROXY", "no_proxy", "SSL_CERT_FILE",
                "NODE_EXTRA_CA_CERTS", "REQUESTS_CA_BUNDLE", "CURL_CA_BUNDLE", "ANTHROPIC_BASE_URL"]
        env = {k: os.environ[k] for k in keep if k in os.environ}
        env.update(HOME=str(d / "home"), TMPDIR=str(tmp))
        # dontAsk still refused normal commands inside the sandbox (writes to $TMPDIR, some heredocs, awk), and some
        # models stop at the first refusal. Auto mode (a safety classifier approves calls) inside the sandbox gave 0
        # false refusals in tests, while the sandbox still blocked writes outside the folder and all network access.
        cmd[cmd.index("dontAsk")] = "auto"
    t0 = time.time()
    with open(d / "stream.jsonl", "w") as out, open(d / "stderr.txt", "w") as err:
        try:
            p = subprocess.run(cmd, cwd=d / "work", env=env, stdin=subprocess.DEVNULL, stdout=out, stderr=err, timeout=TIMEOUT_S)
            exit_code, timed_out = p.returncode, False
        except subprocess.TimeoutExpired:
            exit_code, timed_out = None, True
    wall = time.time() - t0
    res, tools, skills_used, skill_reads = parse_stream(d / "stream.jsonl")
    meta = dict(run, exit_code=exit_code, timed_out=timed_out, wall_s=round(wall, 1),
                cost_usd=(res or {}).get("total_cost_usd"), num_turns=(res or {}).get("num_turns"),
                duration_ms=(res or {}).get("duration_ms"), is_error=(res or {}).get("is_error"),
                subtype=(res or {}).get("subtype"), usage=(res or {}).get("usage"),
                model_usage=(res or {}).get("modelUsage"), final_text=((res or {}).get("result") or "")[:500],
                permission_denials=len((res or {}).get("permission_denials") or []), tools=tools, skills_invoked=skills_used, skill_file_reads=skill_reads)
    (d / "meta.json").write_text(json.dumps(meta, indent=2))
    return meta


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--round", default="A")
    ap.add_argument("--concurrency", type=int, default=6)
    ap.add_argument("--only", default="")
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--dry", action="store_true")
    ap.add_argument("--redo", action="store_true", help="rerun runs that already have meta.json")
    a = ap.parse_args()
    runs = [r for r in matrix(a.round) if a.only in r["id"]]
    if not a.redo:
        runs = [r for r in runs if not (RUNS / r["id"] / "meta.json").exists()]
    if a.limit:
        runs = runs[: a.limit]
    print(f"{len(runs)} runs", flush=True)
    if a.dry:
        for r in runs:
            print(r["id"])
        return
    RUNS.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(a.concurrency) as ex:
        futs = {ex.submit(execute, r): r for r in runs}
        for f in as_completed(futs):
            r = futs[f]
            try:
                m = f.result()
                print(f"done {r['id']} cost=${m['cost_usd']} turns={m['num_turns']} wall={m['wall_s']}s "
                      f"skills={m['skills_invoked']} err={m['is_error']} timeout={m['timed_out']}", flush=True)
            except Exception as e:
                print(f"FAIL {r['id']} {e!r}", flush=True)


if __name__ == "__main__":
    main()
