#!/usr/bin/env python3
"""X Studio Skill Runner — execute an X Studio skill against its preferred runtime (fallback chain).
Usage:
  python skill-run.py <skill> --input-file <file> [--out <file>] [--model <override>]
  python skill-run.py <skill> --input "<text>"   [--out <file>]
Reads skills from:
  1. C:/Users/Mohan/Documents/XStudio-AntiGravity/.agents/skills/<skill>/SKILL.md  (project skills)
Writes execution log to logs/<skill>-<ts>.json. Exit 0 on success.
"""
import json, os, re, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from runtime import chat

PROJECT_SKILLS = r"C:/Users/Mohan/Documents/XStudio-AntiGravity/.agents/skills"
LOGS = os.path.join(HERE, "..", "logs")

def load_skill(name):
    p = os.path.join(PROJECT_SKILLS, name, "SKILL.md")
    if not os.path.exists(p):
        raise FileNotFoundError(f"skill not found: {p}")
    with open(p, encoding="utf-8") as f:
        raw = f.read()
    m = re.match(r"^---\n(.*?)\n---\n(.*)$", raw, re.S)
    fm, body = (m.group(1), m.group(2)) if m else ("", raw)
    meta = {}
    key = None
    for line in fm.splitlines():
        mk = re.match(r"^(\w+):\s*(.*)$", line)
        if mk:
            key = mk.group(1); meta[key] = mk.group(2).strip()
        elif key and line.startswith("  "):
            pass
    # extract the system prompt block: text after last '## پرامپت سیستم' heading
    pm = body.rsplit("## پرامپت سیستم", 1)
    system = pm[1].strip() if len(pm) == 2 else "You are an X Studio agent. Complete the task precisely."
    # stop system prompt at the next markdown section (## ادغام اتوماسیون etc.)
    for stop in ["## ادغام اتوماسیون", "## Integration"]:
        if stop in system:
            system = system.split(stop)[0].strip()
    return meta, system, body

def _looks_complete(text, skill_body):
    """Heuristic completeness check — retry when the model stops mid-output."""
    t = (text or "").strip()
    if len(t) < 20:
        return False
    if "JSON" in skill_body:
        # expect JSON: strip code fences, then require parseable object/array
        s = t
        if s.startswith("```"):
            s = re.sub(r"^```[a-zA-Z]*\n?", "", s)
            s = re.sub(r"\n?```$", "", s)
        try:
            json.loads(s)
        except Exception:
            return False
    return True

def run(skill_name, user_input, model_override=None, attempts_per_model=3):
    meta, system, body = load_skill(skill_name)
    chain = [model_override] if model_override else [meta.get("preferred_model")]
    fb = meta.get("fallback_model")
    if fb and fb not in chain:
        chain.append(fb)
    errors = []
    for model in chain:
        if not model:
            continue
        for attempt in range(attempts_per_model):
            try:
                text, rmeta = chat(model, system, user_input)
                if attempt < attempts_per_model - 1 and not _looks_complete(text, body):
                    errors.append({"model": model, "error": f"incomplete output (attempt {attempt+1}), retrying"})
                    continue
                exec_id = f"EX-{time.strftime('%Y%m%d-%H%M%S')}-{skill_name}"
                log = {"execution_id": exec_id, "skill": skill_name, "model": model,
                       "latency_s": rmeta["latency_s"], "usage": rmeta["usage"], "ts": time.strftime("%Y-%m-%dT%H:%M:%S"),
                       "output_chars": len(text), "attempt": attempt + 1}
                os.makedirs(LOGS, exist_ok=True)
                with open(os.path.join(LOGS, f"{exec_id}.json"), "w", encoding="utf-8") as f:
                    json.dump(log, f, ensure_ascii=False, indent=2)
                return text, rmeta, errors
            except Exception as e:
                errors.append({"model": model, "error": str(e)[:300]})
    raise RuntimeError(json.dumps({"skill": skill_name, "all_models_failed": errors}, ensure_ascii=False))
