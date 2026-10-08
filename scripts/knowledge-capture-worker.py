#!/usr/bin/env python3
"""X Studio Knowledge Capture Worker (SOP-11) — runs via OpenClaw automation daily 18:00.
Finds projects in crm/projects.json with status=Completed not yet captured -> runs
knowledge-capture skill -> writes knowledge/<id>/knowledge-package.md -> marks captured.
Idempotent via knowledge/captured.json.
"""
import json, os, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from skill_run import run

ROOT = os.path.dirname(HERE)
PROJECTS = os.path.join(ROOT, "crm", "projects.json")
CAPTURED = os.path.join(ROOT, "knowledge", "captured.json")
KNOW = os.path.join(ROOT, "knowledge")

def load(path, default):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return default

def main():
    data = load(PROJECTS, {"projects": []})
    captured = load(CAPTURED, [])
    done = [p for p in data.get("projects", []) if p.get("status") == "Completed" and p.get("id") not in captured]
    if not done:
        print("no new Completed projects to capture")
        return
    for p in done:
        pid = p.get("id")
        inp = json.dumps(p, ensure_ascii=False)
        try:
            text, rmeta, errs = run("knowledge-capture", inp)
            outdir = os.path.join(KNOW, str(pid))
            os.makedirs(outdir, exist_ok=True)
            with open(os.path.join(outdir, "knowledge-package.md"), "w", encoding="utf-8") as f:
                f.write(text)
            captured.append(pid)
            with open(CAPTURED, "w", encoding="utf-8") as f:
                json.dump(captured, f, ensure_ascii=False, indent=2)
            # update knowledge index
            idx = load(os.path.join(KNOW, "index.json"), {"packages": []})
            idx["packages"].append({"id": pid, "title": p.get("title", pid), "captured_at": time.strftime("%Y-%m-%d"),
                                    "model": rmeta["model"]})
            with open(os.path.join(KNOW, "index.json"), "w", encoding="utf-8") as f:
                json.dump(idx, f, ensure_ascii=False, indent=2)
            print(f"OK knowledge package for {pid} via {rmeta['model']} ({rmeta['latency_s']}s)")
        except Exception as e:
            print(f"FAIL {pid}: {str(e)[:200]}")

if __name__ == "__main__":
    main()
