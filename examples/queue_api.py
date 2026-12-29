"""Group-chat backend contract. Implement these against your own chat UI/storage.

Endpoints expected (adapt paths to your backend):
  GET  {GROUP_API_BASE}/pending            -> [{"id":1,"target":"critic","title":"...","content":"章节正文"}]
  POST {GROUP_API_BASE}/complete {id, content}
  POST {GROUP_API_BASE}/fail     {id, reason}
  POST {GROUP_API_BASE}/messages {sender, kind, content}
"""
import json, os, urllib.request
def _call(method, path, payload=None):
    base=os.environ.get("GROUP_API_BASE","http://localhost:8000").rstrip("/")
    req=urllib.request.Request(base+path, method=method,
        data=json.dumps(payload).encode() if payload else None,
        headers={"Content-Type":"application/json"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read() or b"{}")
def list_pending_requests(): return _call("GET","/pending")
def complete_request(rid, content): return _call("POST","/complete",{"id":rid,"content":content})
def fail_request(rid, reason): return _call("POST","/fail",{"id":rid,"reason":reason})
def post_message(sender, kind, content): return _call("POST","/messages",{"sender":sender,"kind":kind,"content":content})
