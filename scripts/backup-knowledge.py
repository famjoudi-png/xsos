#!/usr/bin/env python3
"""X Studio Knowledge Backup (SOP-15) — git-commit the x-studio-os repo (daily auto, weekly manual).
Usage: python backup-knowledge.py [--push]
"""
import subprocess, sys, time

REPO = r"C:/Users/Mohan/XStudio-AntiGravity-OS"

def git(*args):
    return subprocess.run(["git", "-C", REPO, *args], capture_output=True, text=True)

if __name__ == "__main__":
    push = "--push" in sys.argv
    status = git("status", "--porcelain")
    if not status.stdout.strip():
        print(f"[{time.strftime('%Y-%m-%d %H:%M')}] nothing to commit — knowledge core clean")
        sys.exit(0)
    git("add", "-A")
    msg = f"knowledge-backup: auto snapshot {time.strftime('%Y-%m-%d %H:%M')}"
    c = git("commit", "-m", msg)
    print(c.stdout.strip() or c.stderr.strip())
    if push:
        p = git("push")
        print(p.stdout.strip() or p.stderr.strip())
    print(f"[{time.strftime('%Y-%m-%d %H:%M')}] backup complete: {msg}")
