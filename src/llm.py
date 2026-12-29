"""OpenAI-compatible chat API client (stdlib only)."""
import json, os, urllib.request

def load_env(path=".env"):
    if os.path.exists(path):
        for line in open(path, encoding="utf-8"):
            line=line.strip()
            if line and not line.startswith("#") and "=" in line:
                k,v=line.split("=",1); os.environ.setdefault(k.strip(), v.strip())

def chat(model, system, user, max_tokens=2000):
    load_env()
    base=os.environ.get("API_BASE","https://api.qnaigc.com/v1").rstrip("/")
    key=os.environ["API_KEY"]  # from .env, never hardcode
    body={"model":model,
          "messages":[{"role":"system","content":system},{"role":"user","content":user}],
          # GPT-5/6 series require max_completion_tokens, not max_tokens
          "max_completion_tokens":max_tokens}
    req=urllib.request.Request(base+"/chat/completions",
        data=json.dumps(body).encode(),
        headers={"Content-Type":"application/json","Authorization":f"Bearer {key}"})
    with urllib.request.urlopen(req, timeout=120) as r:
        data=json.loads(r.read())
    return data["choices"][0]["message"]["content"]
