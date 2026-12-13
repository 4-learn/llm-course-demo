"""同一組鎖定評估集，比較「不給示例」和「給 7 筆示例」的正確率。

這不是微調：沒有訓練任何模型，只是把清理好的示例放進提示（few-shot），
用來體會「先量基線、再決定要不要微調」。回覆每次可能不同。
只送合成文字。需要 .env（見 README），在 repo 根目錄執行：
    python demo/finetuning-data-check/baseline_vs_examples.py
"""

import json
import os

from dotenv import load_dotenv
from openai import OpenAI

FOLDER = "demo/finetuning-data-check/"
LABELS = ["故障回報", "一般詢問", "退換貨"]
EXAMPLES = [  # jsonl_report.py 留下來的 7 筆
    ("印表機一直卡紙", "故障回報"), ("請問週六有營業嗎", "一般詢問"),
    ("尺寸不合想換大一號", "退換貨"), ("可以開統編發票嗎", "一般詢問"),
    ("螢幕開機後全黑", "故障回報"), ("收到的杯子有裂痕要退", "退換貨"),
    ("拆封後不喜歡可以退嗎", "退換貨"),
]


def ask(client, q, shots):
    msgs = [{"role": "system",
             "content": f"把客服訊息分成其中一類：{'、'.join(LABELS)}。只回類別名稱。"}]
    for text, label in shots:
        msgs += [{"role": "user", "content": text},
                 {"role": "assistant", "content": label}]
    msgs.append({"role": "user", "content": q})
    r = client.chat.completions.create(model=os.environ["LLM_MODEL"],
                                       messages=msgs, max_completion_tokens=2048)
    return (r.choices[0].message.content or "").strip()


load_dotenv(".env")
client = OpenAI(api_key=os.environ["LLM_API_KEY"],
                base_url=os.environ["LLM_BASE_URL"])
cases = []
with open(FOLDER + "eval.jsonl", encoding="utf-8") as f:
    for line in f:
        m = json.loads(line)["messages"]
        cases.append((m[0]["content"], m[-1]["content"]))

for name, shots in [("不給示例", []), ("給 7 筆示例", EXAMPLES)]:
    right = 0
    print(f"== {name}")
    for q, want in cases:
        got = ask(client, q, shots)
        ok = got == want
        right += ok
        print(f"  {'✓' if ok else '✗'} {q} → {got[:12]}（應為 {want}）")
    print(f"  正確 {right}/{len(cases)}")
