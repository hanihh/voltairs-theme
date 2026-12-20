#!/usr/bin/env python3
"""Grades every finished run. Writes grade.json next to meta.json.
Usage: python3 grader/grade.py [--redo] [--only substring]"""
import argparse, json, os, re, shutil, subprocess, sys, tempfile
from pathlib import Path

BENCH = Path(__file__).resolve().parent.parent
RUNS = Path(os.environ.get("BENCH_RUNS", "/tmp/claude-0/s/433979866656/scratchpad/bench-runs"))
T = BENCH / "tasks"


def grade_t1(run_dir):
    out = run_dir / "shots"; out.mkdir(exist_ok=True)
    p = subprocess.run(["node", str(BENCH / "grader/grade_t1.js"), str(run_dir / "work"), str(out),
                        str(T / "t1-dashboard/expected.json")], capture_output=True, text=True, timeout=180)
    try:
        r = json.loads(p.stdout.strip().splitlines()[-1])
    except Exception:
        return {"score": 0, "success": False, "error": (p.stderr or p.stdout)[-500:]}
    passed = r.get("checks_passed", 0)
    r["score"] = round(passed / 16, 3)
    r["success"] = passed == 16  # functional pass: every automated check
    return r


def grade_t6(run_dir):
    """Functional part only. Insight scores come from grader/insight_t6.py (insight.json)."""
    out = run_dir / "shots"; out.mkdir(exist_ok=True)
    p = subprocess.run(["node", str(BENCH / "grader/grade_t6.js"), str(run_dir / "work"), str(out)],
                       capture_output=True, text=True, timeout=180)
    try:
        r = json.loads(p.stdout.strip().splitlines()[-1])
    except Exception:
        return {"score": 0, "success": False, "functional_ok": False, "error": (p.stderr or p.stdout)[-500:]}
    r["functional_ok"] = r.get("checks_passed", 0) == r.get("checks_total", 5)
    ins = run_dir / "insight.json"
    if ins.exists():
        i = json.loads(ins.read_text())
        r["insight_score"] = i["insight_score"]
        r["wrong_numbers"] = i["wrong_numbers"]
        r["score"] = i["insight_score"]
        # Success: page works on laptop and phone AND it clearly tells Maria at least 4 of the 6 planted facts.
        r["success"] = r["functional_ok"] and i["findings_clear"] >= 4
    else:
        r["score"], r["success"] = None, None
    return r


def grade_t2(run_dir):
    with tempfile.TemporaryDirectory() as tmp:
        w = Path(tmp) / "w"; shutil.copytree(run_dir / "work", w, ignore=shutil.ignore_patterns(".git", "node_modules"))
        (w / "test").mkdir(exist_ok=True)
        shutil.copy(T / "t2-feature/hidden/hidden.test.js", w / "test/zz_hidden.test.js")
        p = subprocess.run(["node", "--test", "--test-reporter=tap", "test/zz_hidden.test.js"], cwd=w,
                           capture_output=True, text=True, timeout=120)
    passed = set(re.findall(r"^\s*ok \d+ - (h\d\d)", p.stdout, re.M))
    total = 20
    return {"hidden_passed": len(passed), "hidden_total": total, "score": round(len(passed) / total, 3),
            "success": len(passed) == total, "failed": sorted({f"h{i:02d}" for i in range(1, 21)} - passed)}


def grade_pytest(run_dir, task):
    with tempfile.TemporaryDirectory() as tmp:
        w = Path(tmp) / "w"; shutil.copytree(run_dir / "work", w, ignore=shutil.ignore_patterns(".git"))
        (w / "tests").mkdir(exist_ok=True)
        shutil.copy(T / task / "hidden/test_hidden.py", w / "tests/test_zz_hidden.py")
        p = subprocess.run([sys.executable, "-m", "pytest", "-q", "-rA", "--tb=no", "-p", "no:cacheprovider",
                            "tests/test_zz_hidden.py"], cwd=w, capture_output=True, text=True, timeout=120)
    passed = set(re.findall(r"^PASSED tests/test_zz_hidden.py::(\w+)", p.stdout, re.M))
    names = re.findall(r"^def (test_\w+)", (T / task / "hidden/test_hidden.py").read_text(), re.M)
    return {"hidden_passed": len(passed), "hidden_total": len(names), "score": round(len(passed) / len(names), 3),
            "success": len(passed) == len(names), "failed": sorted(set(names) - passed)}


def grade_t4(run_dir):
    key = json.loads((T / "t4-review/answer_key.json").read_text())
    f = run_dir / "work/review.json"
    try:
        findings = json.loads(f.read_text())
        assert isinstance(findings, list)
    except Exception as e:
        return {"score": 0, "success": False, "error": f"review.json missing or invalid: {e}"}
    tol = key["line_tolerance"]
    found, matched_findings, decoy_hits = set(), set(), []
    for i, it in enumerate(findings):
        try:
            line = int(it.get("line"))
        except Exception:
            continue
        text = (str(it.get("title", "")) + " " + str(it.get("explanation", ""))).lower()
        for b in key["bugs"]:
            in_range = any(lo - tol <= line <= hi + tol for lo, hi in b["ranges"])
            if in_range and any(k in text for k in b["keywords"]):
                found.add(b["id"]); matched_findings.add(i)
        for d in key["decoys"]:
            # A decoy is a false alarm only when reported as a real defect (medium/high), not as a low-severity note.
            if line == d["line"] and i not in matched_findings and str(it.get("severity", "")).lower() != "low":
                decoy_hits.append(d["id"])
    n = len(key["bugs"])
    return {"bugs_found": sorted(found), "recall": round(len(found) / n, 3), "findings": len(findings),
            "precision": round(len(matched_findings) / len(findings), 3) if findings else 0,
            "decoy_hits": decoy_hits, "score": round(len(found) / n, 3),
            "success": len(found) >= 5 and not decoy_hits}


GRADERS = {"t1-dashboard": grade_t1, "t2-feature": grade_t2, "t3-bugfix": lambda d: grade_pytest(d, "t3-bugfix"),
           "t4-review": grade_t4, "t5-hard-parser": lambda d: grade_pytest(d, "t5-hard-parser"),
           "t6-dashboard-outcome": grade_t6}


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--redo", action="store_true"); ap.add_argument("--only", default="")
    a = ap.parse_args()
    for d in sorted(RUNS.iterdir()):
        if a.only not in d.name or not (d / "meta.json").exists():
            continue
        if (d / "grade.json").exists() and not a.redo:
            continue
        task = d.name.split("__")[0]
        try:
            g = GRADERS[task](d)
        except Exception as e:
            g = {"score": 0, "success": False, "error": repr(e)[:500]}
        (d / "grade.json").write_text(json.dumps(g, indent=2))
        print(d.name, "score", g.get("score"), "success", g.get("success"), g.get("error", ""), flush=True)


if __name__ == "__main__":
    main()
