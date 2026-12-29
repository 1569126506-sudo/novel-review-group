"""Usage: python3 examples/review_chapter.py examples/sample_chapter.md"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__),"..","src"))
from llm import chat, load_env
from prompts import PROMPTS, MODELS_ENV
load_env()
text=open(sys.argv[1], encoding="utf-8").read()
for role in ["critic","reviewer","editor"]:  # 挑刺 -> 审核 -> 审改
    print(f"\n===== {role} =====\n")
    print(chat(os.environ[MODELS_ENV[role]], PROMPTS[role], text))
