#!/usr/bin/env python3
"""X Studio Model Benchmark (SOP-13) — 3 standard tasks on the 3 real runtimes.
Usage: python run-benchmark.py [--quick]
Writes: benchmarks/<YYYY-MM>-benchmark.md + updates runtime-router model_benchmark.last_run.
"""
import json, os, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from runtime import chat

BENCH = os.path.join(HERE, "..", "benchmarks")
CFG = os.path.join(HERE, "..", "configs", "runtime-router.yaml")

MODELS = ["nvidia/nemotron-3.5-lightning-30b-a3b", "nvidia/nemotron-3-ultra-550b-a55b", "ollama/hermes3:3b"]
# 1xai حذف شد — بدون API key (HTTP 401). تا ست‌شدن کلید، در benchmark شرکت نمی‌کند.

TASKS = {
    "strategy": {
        "system": "You are X Strategist inside X Studio. Be direct, structured, max 250 words.",
        "prompt": "Analyze: a Tehran-based boutique coffee brand wants to expand with a launch campaign. Market insight + strategic direction + 2 risks.",
    },
    "creative": {
        "system": "You are X Creative Director inside X Studio. Be concrete, max 250 words.",
        "prompt": "Generate 2 distinct creative concepts for the coffee brand launch campaign. Each: title, one-line idea, execution.",
    },
    "production": {
        "system": "You are X Producer inside X Studio. Be terse and structured.",
        "prompt": "Break the coffee brand launch into 5 production tasks with dependencies and owner roles.",
    },
}

def score(text, task):
    """Heuristic quality score 0-100: length, structure, completeness."""
    s = 40
    words = len(text.split())
    if words >= 80: s += 15
    if words >= 150: s += 10
    s += min(15, text.count("\n") * 1.5)
    heads = len(re.findall(r"^#{1,3} ", text, re.M)) if (re := __import__("re")) else 0
    s += min(10, heads * 2)
    if task == "strategy" and ("ریسک" in text or "risk" in text.lower()): s += 5
    if task == "creative" and text.count("title") + text.count("عنوان") >= 2: s += 5
    if task == "production" and ("owner" in text.lower() or "مسئول" in text): s += 5
    return min(100, round(s))

if __name__ == "__main__":
    quick = "--quick" in sys.argv
    models = MODELS[:1] if quick else MODELS
    os.makedirs(BENCH, exist_ok=True)
    rows, raw = [], {}
    for model in models:
        raw[model] = {}
        for task, spec in TASKS.items():
            try:
                text, meta = chat(model, spec["system"], spec["prompt"], max_tokens=800, timeout=240)
                raw[model][task] = {"text": text, "latency_s": meta["latency_s"], "score": score(text, task)}
            except Exception as e:
                raw[model][task] = {"error": str(e)[:200], "score": 0, "latency_s": 0}
    # Build markdown report
    lines = [f"# X Studio Model Benchmark — {time.strftime('%Y-%m')}", "",
             f"**تاریخ:** {time.strftime('%Y-%m-%d %H:%M')} · **حالت:** {'quick (فقط Nemotron)' if quick else 'complete (۳ مدل)'}", "",
             "| مدل | task | امتیاز | زمان (s) |", "|-----|------|--------|----------|"]
    for model in models:
        for task in TASKS:
            r = raw[model].get(task, {})
            label = model.split("/")[-1]
            if "error" in r:
                lines.append(f"| {label} | {task} | خطا | - |")
            else:
                lines.append9 if False else None
            if "error" not in r:
                lines.append(f"| {label} | {task} | {r['score']} | {r['latency_s']} |")
    # averages
    lines += ["", "| مدل | میانگین امتیاز | میانگین زمان |", "|-----|----------------|--------------|"]
    for model in models:
        scores = [raw[model][t].get("score", 0) for t in TASKS if "error" not in raw[model].get(t, {})]
        lat = [raw[model][t].get("latency_s", 0) for t in TASKS if "error" not in raw[model].get(t, {})]
        if scores:
            lines.append(f"| {model.split('/')[-1]} | {round(sum(scores)/len(scores))} | {round(sum(lat)/len(lat),1)} |")
    lines += ["", "## نتیجه برای Runtime Router", ""]
    best = max(models, key=lambda m: sum(raw[m][t].get("score", 0) for t in TASKS if "error" not in raw[m].get(t, {})))
    lines.append(f"- بهترین مدل میانگین: **{best}**")
    lines.append("- توجه: نتیجه heuristic است؛ به‌روزرسانی router نیاز به تأیید انسانی دارد (SOP-13).")
    report = "\n".join(lines)
    outp = os.path.join(BENCH, f"{time.strftime('%Y-%m')}-benchmark.md")
    with open(outp, "w", encoding="utf-8") as f:
        f.write(report)
    # update router last_run
    try:
        with open(CFG, encoding="utf-8") as f:
            cfg = f.read()
        cfg = cfg.replace("last_run: null", f"last_run: \"{time.strftime('%Y-%m-%d')}\"")
        with open(CFG, "w", encoding="utf-8") as f:
            f.write(cfg)
    except Exception as e:
        print("router update skipped:", e)
    print("BENCHMARK WRITTEN:", outp)
    for model in models:
        for task in TASKS:
            r = raw[model].get(task, {})
            print(f"  {model.split('/')[-1]:28s} {task:11s} score={r.get('score',0):3d} latency={r.get('latency_s',0):6.1f}s {'ERR' if 'error' in r else ''}")
