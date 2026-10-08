#!/usr/bin/env python3
"""X Studio Skill Runner CLI — thin wrapper over skill_run module.
Usage:
  python skill-run.py <skill> --input-file <file> [--out <file>] [--model <override>]
  python skill-run.py <skill> --input "<text>"   [--out <file>]
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from skill_run import run

if __name__ == "__main__":
    args = sys.argv[1:]
    if not args:
        print("usage: skill-run.py <skill> --input-file <file> | --input <text> [--out <file>] [--model <id>]"); sys.exit(1)
    skill, inp, out, model = None, None, None, None
    i = 0
    while i < len(args):
        if args[i] == "--input-file": inp = open(args[i+1], encoding="utf-8").read(); i += 2
        elif args[i] == "--input": inp = args[i+1]; i += 2
        elif args[i] == "--out": out = args[i+1]; i += 2
        elif args[i] == "--model": model = args[i+1]; i += 2
        else: skill = args[i]; i += 1
    text, rmeta, errs = run(skill, inp, model)
    if out:
        with open(out, "w", encoding="utf-8") as f:
            f.write(text)
    print(f"[{rmeta['model']} \u00b7 {rmeta['latency_s']}s]", flush=True)
    print(text)
    if errs:
        print("RETRIES/FALLBACKS:", json.dumps(errs, ensure_ascii=False), file=sys.stderr)
