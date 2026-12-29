"""Poll pending @requests from your group-chat backend, call the real model, fill back."""
import os, time, sys
sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(__file__),"..","examples"))
from llm import chat, load_env
from prompts import PROMPTS, MODELS_ENV
from queue_api import list_pending_requests, complete_request, fail_request

def handle(req):
    role=req["target"]  # critic / reviewer / editor / assistant
    model=os.environ[MODELS_ENV[role]]
    reply=chat(model, PROMPTS[role], req["content"])  # real API call; raises on failure
    complete_request(req["id"], reply)

def main():
    load_env()
    interval=int(os.environ.get("POLL_INTERVAL_SECONDS","180"))
    while True:
        for req in list_pending_requests():
            try: handle(req)
            except Exception as e: fail_request(req["id"], str(e))  # honest failure, no fake reply
        time.sleep(interval)

if __name__=="__main__": main()
