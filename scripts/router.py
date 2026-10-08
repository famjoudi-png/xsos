#!/usr/bin/env python3
"""X Studio Runtime Router (D-10) — resolve preferred model + fallback chain for a task type.
Usage: python router.py <task_type>          -> prints preferred model id
       python router.py <task_type> --all    -> prints preferred + fallbacks as JSON
Reads: configs/runtime-router.yaml (lightweight parser, no deps)
"""
import json, re, sys, os

HERE = os.path.dirname(os.path.abspath(__file__))
CFG = os.path.join(HERE, "..", "configs", "runtime-router.yaml")

def load_routes():
    routes, cur = [], None
    with open(CFG, encoding="utf-8") as f:
        for line in f:
            m = re.match(r"\s*-\s*task_type:\s*(\w+)", line)
            if m:
                cur = {"task_type": m.group(1)}
                routes.append(cur)
                continue
            if cur is not None:
                m = re.match(r"\s*preferred:\s*(\S+)", line)
                if m:
                    cur["preferred"] = m.group(1)
                    continue
                m = re.match(r"\s*fallback:\s*\[(.*)\]", line)
                if m:
                    cur["fallback"] = [x.strip() for x in m.group(1).split(",") if x.strip()]
    return routes

def resolve(task_type):
    for r in load_routes():
        if r["task_type"] == task_type:
            return r
    return None

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("usage: router.py <task_type> [--all]"); sys.exit(1)
    r = resolve(sys.argv[1])
    if not r:
        print(json.dumps({"error": f"unknown task_type: {sys.argv[1]}"})); sys.exit(2)
    if "--all" in sys.argv:
        print(json.dumps(r, ensure_ascii=False))
    else:
        print(r["preferred"])
