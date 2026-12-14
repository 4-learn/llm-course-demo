"""微調後的獨立評估：用同一組鎖定的 8 題（eval.jsonl），重考地端模型。

用途：微調（例如 LoRA）之後，把模型放到本機的 Ollama，
再用「和基線同一組、沒混進訓練」的 8 題重考，才能和
baseline_vs_examples.py 的基線分數公平比較。

需要：本機已啟動 Ollama（OpenAI 相容端點），並在 .env 設定
    LOCAL_BASE_URL=http://localhost:11434/v1
    LOCAL_MODEL=qwen3:4b-instruct
沒有 Ollama 時會清楚失敗，不會假造回覆。在 repo 根目錄執行：
    python demo/finetuning-data-check/eval_local.py
"""

import json
import os
import sys

from dotenv import load_dotenv
from openai import APIConnectionError, OpenAI

FOLDER = "demo/finetuning-data-check/"
LABELS = ["故障回報", "一般詢問", "退換貨"]

load_dotenv(".env")
base_url = os.environ.get("LOCAL_BASE_URL", "http://localhost:11434/v1")
model = os.environ.get("LOCAL_MODEL", "")
if not model or "待定" in model:
    print("請先在 .env 設定 LOCAL_MODEL（要評估的地端模型名稱）")
    sys.exit(1)

# Ollama 不檢查金鑰，但 OpenAI 套件規定要填一個字串
client = OpenAI(api_key="ollama", base_url=base_url, timeout=60)

cases = []  # 鎖定的評估集：(問題, 標準答案)
with open(FOLDER + "eval.jsonl", encoding="utf-8") as f:
    for line in f:
        m = json.loads(line)["messages"]
        cases.append((m[0]["content"], m[-1]["content"]))

right = 0
print(f"== 地端模型 {model}")
for q, want in cases:
    msgs = [{"role": "system",
             "content": f"把客服訊息分成其中一類：{'、'.join(LABELS)}。只回類別名稱。"},
            {"role": "user", "content": q}]
    try:
        r = client.chat.completions.create(model=model, messages=msgs)
    except APIConnectionError:
        print(f"連不到地端模型（{base_url}），請確認 Ollama 已啟動")
        sys.exit(1)
    got = (r.choices[0].message.content or "").strip()
    ok = got == want
    right += ok
    print(f"  {'✓' if ok else '✗'} {q} → {got[:12]}（應為 {want}）")
print(f"  正確 {right}/{len(cases)}")
