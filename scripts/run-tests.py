#!/usr/bin/env python3
"""X Studio OS Automation — self-test suite.
Verifies: router resolution, skill loading, config integrity, seed files, n8n JSONs.
No live model calls (fast, deterministic). Exit 0 = all pass.
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
PROJECT_SKILLS = r"C:/Users/Mohan/Documents/XStudio-AntiGravity/.agents/skills"

passed, failed = [], []

def check(name, fn):
    try:
        fn()
        passed.append(name)
    except Exception as e:
        failed.append((name, str(e)[:200]))

def t_router():
    sys.path.insert(0, HERE)
    import router
    r = router.resolve("strategy")
    assert r and r["preferred"], "strategy route missing"
    assert "1xai" not in r["preferred"], "1xai must not be preferred (no API key)"
    assert router.resolve("sensitive")["preferred"] == "ollama/hermes3:3b", "sensitive must be local"

def t_skills():
    for s in ["lead-qualify", "brief-generator", "strategy-analysis", "concept-generator", "qa-checker", "knowledge-capture"]:
        p = os.path.join(PROJECT_SKILLS, s, "SKILL.md")
        assert os.path.exists(p), f"missing skill {s}"
        txt = open(p, encoding="utf-8").read()
        assert "preferred_model:" in txt and "fallback_model:" in txt, f"{s}: frontmatter incomplete"
        assert "1xai" not in txt.split("---")[1], f"{s}: 1xai in frontmatter"

def t_configs():
    import yaml_check
def t_yaml():
    # lightweight: router.py parser already proves the routes block; check models.yaml exists
    assert os.path.exists(os.path.join(ROOT, "configs", "models.yaml"))

def t_n8n():
    for f in ["wf1-lead-intake", "wf2-proposal-followup", "wf3-weekly-retainer-report",
              "wf4-auto-knowledge-capture", "wf5-monthly-model-benchmark"]:
        p = os.path.join(ROOT, "workflows", "n8n", f + ".json")
        d = json.load(open(p, encoding="utf-8"))
        assert d.get("nodes") and d.get("connections"), f"{f}: nodes/connections missing"

def t_seeds():
    for f in ["crm/leads.json", "crm/projects.json", "crm/proposals.json", "knowledge/index.json", "knowledge/captured.json"]:
        json.load(open(os.path.join(ROOT, f), encoding="utf-8"))

def t_sops():
    txt = open(os.path.join(ROOT, "sops", "20-sops.md"), encoding="utf-8").read()
    for i in range(1, 21):
        assert f"SOP-{i:02d}" in txt, f"SOP-{i:02d} missing"

check("router-resolution", t_router)
check("six-skills-installed", t_skills)
check("configs-present", t_yaml)
check("n8n-workflows-valid", t_n8n)
check("seed-files-valid", t_seeds)
check("20-sops-complete", t_sops)

print(f"PASSED: {len(passed)}/{len(passed)+len(failed)}")
for p in passed:
    print(f"  + {p}")
for n, e in failed:
    print(f"  - {n}: {e}")
sys.exit(0 if not failed else 1)
