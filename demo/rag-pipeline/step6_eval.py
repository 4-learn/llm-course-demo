"""第 6 步：找得準不準？用 12 題量一次。

questions.jsonl 每題標了答案在哪一段（gold）。先跑過 step4_index.py，再執行：
    python demo/rag-pipeline/step6_eval.py
"""
import json

from step4_index import load_index
from step5_ask import search

index = load_index()
with open("demo/rag-pipeline/questions.jsonl", encoding="utf-8") as f:
    questions = [json.loads(line) for line in f if line.strip()]

first = 0       # 第 1 名就對
in_top3 = 0     # 前 3 名裡有
for q in questions:
    found = search(index, q["q"])
    sources = [c["source"] for score, c in found]      # 找到的 3 塊各來自哪一段
    first += sources[0] == q["gold"]
    in_top3 += q["gold"] in sources
    print("✓" if q["gold"] in sources else "✗", q["q"], "→", sources[0])
print(f"第 1 名就對：{first}／{len(questions)}")
print(f"前 3 名裡有：{in_top3}／{len(questions)}")
