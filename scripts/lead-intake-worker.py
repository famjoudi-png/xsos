#!/usr/bin/env python3
"""X Studio Lead Intake Worker (SOP-01) — runs via OpenClaw automation every 10m.
Scans inbox/leads/*.json -> runs lead-qualify skill -> appends result to crm/leads.json
-> moves processed file to inbox/leads/processed/. Idempotent: failed files stay for retry.
"""
import json, os, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from skill_run import run

ROOT = os.path.dirname(HERE)
INBOX = os.path.join(ROOT, "inbox", "leads")
PROCESSED = os.path.join(INBOX, "processed")
CRM = os.path.join(ROOT, "crm", "leads.json")

def load_crm():
    try:
        with open(CRM, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {"leads": []}

def save_crm(crm):
    with open(CRM, "w", encoding="utf-8") as f:
        json.dump(crm, f, ensure_ascii=False, indent=2)

def main():
    os.makedirs(PROCESSED, exist_ok=True)
    files = [f for f in os.listdir(INBOX) if f.endswith(".json")]
    if not files:
        print("no pending leads")
        return
    crm = load_crm()
    for fname in files:
        path = os.path.join(INBOX, fname)
        try:
            with open(path, encoding="utf-8") as f:
                lead = json.load(f)
        except Exception as e:
            print(f"SKIP {fname}: invalid json ({e})")
            continue
        lead_id = lead.get("lead_id") or f"LEAD-{time.strftime('%Y%m%d')}-{fname[:8]}"
        lead["lead_id"] = lead_id
        inp = json.dumps(lead, ensure_ascii=False)
        try:
            text, rmeta, errs = run("lead-qualify", inp)
            entry = {"lead_id": lead_id, "name": lead.get("name"), "contact": lead.get("contact"),
                     "source": lead.get("source"), "created_at": lead.get("created_at"),
                     "qualification": text, "model": rmeta["model"], "latency_s": rmeta["latency_s"],
                     "qualified_at": time.strftime("%Y-%m-%dT%H:%M:%S")}
            crm["leads"].append(entry)
            save_crm(crm)
            dest = os.path.join(PROCESSED, fname)
            os.replace(path, dest)
            print(f"OK {lead_id} via {rmeta['model']} ({rmeta['latency_s']}s)")
            if errs:
                print(f"  retries: {len(errs)}")
        except Exception as e:
            print(f"FAIL {lead_id}: {str(e)[:200]} — left in inbox for retry")

if __name__ == "__main__":
    main()
