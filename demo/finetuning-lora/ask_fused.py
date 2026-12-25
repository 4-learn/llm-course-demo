"""第 14 講第 7 關：用第 05 講的 OpenAI SDK，問 Ollama 上融合過的模型。

和第 13 講 ollama_chat.py 同一套寫法，只換 model=。要先跑完 fuse.py 三步，並開著 Ollama：
    python demo/finetuning-lora/ask_fused.py             # 原 6 題
    python demo/finetuning-lora/ask_fused.py --exam30    # 30 題
    python demo/finetuning-lora/ask_fused.py --base      # 對照：沒融合的原模型
"""
import argparse
import json
from pathlib import Path

from openai import OpenAI

DATA = Path(__file__).resolve().parent / "data"
MODEL = "lib-lora"                     # fuse.py 匯入 Ollama 時取的名字（--base 改考原模型）


def rows(name):
    out = []
    for line in (DATA / f"{name}.jsonl").read_text(encoding="utf-8").splitlines():
        user, answer = json.loads(line)["messages"]
        out.append((user["content"], answer["content"]))
    return out


parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--exam30", action="store_true")
parser.add_argument("--base", action="store_true", help="改考原模型 lib-base（對照組）")
args = parser.parse_args()
test = rows("exam30" if args.exam30 else "test")
model = "lib-base" if args.base else MODEL

client = OpenAI(base_url="http://127.0.0.1:11434/v1",  # 本機 Ollama（第 13 講）
                api_key="ollama", max_retries=0)
ok = 0
for question, expected in test:
    reply = client.chat.completions.create(
        model=model,
        messages=[{"role": "user", "content": question}],   # 提示詞什麼都不加
        temperature=0, max_tokens=16)                       # 每次一樣、只要代碼
    got = reply.choices[0].message.content.strip()
    ok += got == expected
    print(f"{question.splitlines()[-1]}｜預期 {expected}｜輸出 {got!r}")
print(f"{model}｜完全相符：{ok}/{len(test)}")
