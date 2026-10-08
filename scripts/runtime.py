#!/usr/bin/env python3
"""X Studio runtime client — call an OpenAI-compatible model via provider config.
Reads provider baseUrl/apiKey from ~/.openclaw/openclaw.json (never prints keys).
Stdlib only. Used by skill-run.py and run-benchmark.py.
"""
import json, os, time, urllib.request, urllib.error

OPENCLAW_CFG = os.path.expanduser("~/.openclaw/openclaw.json")

def _providers():
    with open(OPENCLAW_CFG, encoding="utf-8") as f:
        d = json.load(f)
    return d.get("models", {}).get("providers", {})

def _find_provider_for_model(model_id):
    """model ids look like 'provider/model' or a bare id inside a provider."""
    provs = _providers()
    if "/" in model_id:
        p, m = model_id.split("/", 1)
        if p in provs:
            return p, m, provs[p]
    for p, v in provs.items():
        for mm in v.get("models", []):
            if mm.get("id") == model_id:
                return p, model_id, v
    raise RuntimeError(f"model not found in openclaw.json: {model_id}")

def chat(model_id, system, user, max_tokens=1200, temperature=0.7, timeout=180):
    """One chat completion. Returns (text, meta) — never exposes the key."""
    prov_name, model, prov = _find_provider_for_model(model_id)
    api = prov.get("api", "openai-completions")
    base = prov.get("baseUrl", "").rstrip("/")
    if api == "ollama":
        url = f"{base}/api/chat"
        payload = {"model": model, "stream": False,
                   "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}],
                   "options": {"temperature": temperature}}
    else:
        # openai-completions: send the FULL model id (provider prefix included)
        url = f"{base}/chat/completions"
        payload = {"model": model_id, "max_tokens": max_tokens, "temperature": temperature,
                   "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}]}
        # Nemotron 3.x: disable reasoning mode for clean, fast JSON output
        # (verified 2026-10-08: 3s vs 30-50s, no thinking leakage into content)
        if "nemotron" in model_id.lower():
            payload["chat_template_kwargs"] = {"thinking": False}
    headers = {"Content-Type": "application/json"}
    key = prov.get("apiKey", "")
    if key and not key.startswith("${") and api != "ollama":
        headers["Authorization"] = f"Bearer {key}"
    t0 = time.time()
    req = urllib.request.Request(url, data=json.dumps(payload).encode("utf-8"), headers=headers, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            data = json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"{prov_name} HTTP {e.code}: {e.read()[:200].decode('utf-8', 'ignore')}")
    latency = round(time.time() - t0, 1)
    if api == "ollama":
        text = data.get("message", {}).get("content", "")
        usage = {"prompt": data.get("prompt_eval_count"), "completion": data.get("eval_count")}
    else:
        text = (data.get("choices") or [{}])[0].get("message", {}).get("content", "")
        usage = data.get("usage", {})
    meta = {"provider": prov_name, "model": model_id, "latency_s": latency, "usage": usage}
    return text, meta

if __name__ == "__main__":
    import sys
    print("providers:", ", ".join(_providers().keys()))
