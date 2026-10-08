#!/usr/bin/env python3
"""X Studio Proposal Follow-up Worker (SOP-03) — runs via OpenClaw automation daily 10:00.
Finds proposals sent >=48h ago with no reply in crm/proposals.json -> generates a
follow-up message with the model (brief-generator skill, followup mode) -> appends
to crm/followups.json and marks the proposal follow_up=sent. Idempotent.
"""
import json, os, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from skill_run import run

ROOT = os.path.dirname(HERE)
PROPOSALS = os.path.join(ROOT, "crm", "proposals.json")
FOLLOWUPS = os.path.join(ROOT, "crm", "followups.json")

def load(path, default):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return default

def main():
    proposals = load(PROPOSALS, {"proposals": []}).get("proposals", [])
    followups = load(FOLLOWUPS, {"followups": []})
    now = time.time()
    due = [p for p in proposals
           if p.get("status") == "sent"
           and not p.get("follow_up_sent")
           and p.get("sent_at")
           and (now - time.mktime(time.strptime(p["sent_at"][:19], "%Y-%m-%dT%H:%M:%S"))) >= 48 * 3600]
    if not due:
        print("no proposals due for follow-up")
        return
    os.makedirs(os.path.dirname(FOLLOWUPS), exist_ok=True)
    for p in due:
        inp = json.dumps({"mode": "followup-message", "proposal": p,
                          "instruction": "یک پیام پیگیری محترمانه و کوتاه (۳-۴ جمله) برای مشتری که ۴۸ ساعت از ارسال Proposal گذشته و پاسخی نداده. لحن حرفه‌ای، بدون فشار."}, ensure_ascii=False)
        try:
            text, rmeta, errs = run("brief-generator", inp)
            followups["followups"].append({
                "proposal_id": p.get("id"), "client": p.get("client"),
                "message": text, "model": rmeta["model"], "latency_s": rmeta["latency_s"],
                "generated_at": time.strftime("%Y-%m-%dT%H:%M:%S"), "sent": False})
            p["follow_up_sent"] = True
            print(f"OK follow-up for {p.get('id')} via {rmeta['model']} ({rmeta['latency_s']}s)")
        except Exception as e:
            print(f"FAIL {p.get('id')}: {str(e)[:200]}")
    with open(FOLLOWUPS, "w", encoding="utf-8") as f:
        json.dump(followups, f, ensure_ascii=False, indent=2)
    with open(PROPOSALS, "w", encoding="utf-8") as f:
        json.dump({"proposals": proposals}, f, ensure_ascii=False, indent=2)

if __name__ == "__main__":
    main()
