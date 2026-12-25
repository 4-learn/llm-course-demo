"""第 14 講第 7 關 ④：用第 05 講的 OpenAI SDK，考 Ollama 上融合過的模型。

和第 13 講 ollama_chat.py 同一套寫法，只換 model=。要先開著 Ollama。在 repo 根目錄執行：
    python demo/finetuning-lora/ask_fused.py
"""
import json

from openai import APIConnectionError, NotFoundError, OpenAI

# ---------- 設定 ----------
MODEL = "lib-lora"   # 考誰："lib-lora" 融合後的模型；"lib-base" 原模型（對照組）
EXAM30 = False       # False：原 6 題；True：30 題
# --------------------------

if EXAM30:
    path = "demo/finetuning-lora/data/exam30.jsonl"
else:
    path = "demo/finetuning-lora/data/test.jsonl"

client = OpenAI(base_url="http://127.0.0.1:11434/v1",   # 本機 Ollama（第 13 講）
                api_key="ollama", max_retries=0)
ok = 0
total = 0
with open(path, encoding="utf-8") as f:
    for line in f:
        messages = json.loads(line)["messages"]
        question = messages[0]["content"]
        expected = messages[1]["content"]
        try:
            reply = client.chat.completions.create(
                model=MODEL,
                messages=[{"role": "user", "content": question}],   # 提示詞什麼都不加
                temperature=0,                                      # 每次答案一樣
                max_tokens=16)                                      # 只要代碼，不用長
        except APIConnectionError:
            print("連不到 Ollama（127.0.0.1:11434）：請先開啟 Ollama，並照順序跑 to_gguf.py、to_ollama.py")
            raise SystemExit(1)
        except NotFoundError:
            print(f"Ollama 裡找不到模型 {MODEL}：請先跑 to_ollama.py（用 ollama list 看有哪些模型）")
            raise SystemExit(1)
        got = reply.choices[0].message.content.strip()
        if got == expected:
            ok += 1
        total += 1
        print(f"{question.splitlines()[-1]}｜預期 {expected}｜輸出 {got}")
print(f"{MODEL}｜完全相符：{ok}/{total}")
