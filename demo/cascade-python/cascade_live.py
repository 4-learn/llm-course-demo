"""選修 E10（進階）：級聯的中間區，改成真的問模型（需要 .env）。

這不是 VLM：送出去的是 cases.csv 的「合成文字描述」，不是圖片（模擬）。
YOLO 的 conf 仍是模擬分數；只有 LOW <= conf < HIGH 的那幾張才呼叫模型，
其餘照樣由 YOLO 直接決定——所以呼叫次數就是「VLM 呼叫數」。
在 repo 根目錄執行：
    python demo/cascade-python/cascade_live.py
回覆每次可能不同。
"""

import csv
import os
import time
from collections import Counter

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv(".env")
client = OpenAI(api_key=os.environ["LLM_API_KEY"],
                base_url=os.environ["LLM_BASE_URL"])
LOW, HIGH = 0.39, 0.68
PROMPT = ("你是產品外觀檢查員。根據描述判斷螺帽有沒有瑕疵。"
          "只回一個詞：yes、no 或 unknown（真的無法判斷時）。\n描述：")

with open("demo/cascade-python/cases.csv", encoding="utf-8") as f:
    cases = list(csv.DictReader(f))


def ask_model(text):
    """問模型；回覆不是 yes/no 就當 unknown（送人工）。"""
    reply = client.chat.completions.create(
        model=os.environ["LLM_MODEL"],
        messages=[{"role": "user", "content": PROMPT + text}],
        max_completion_tokens=4096,
    ).choices[0].message.content or ""
    word = reply.strip().lower().strip(".。")
    return word if word in ("yes", "no") else "human"


def decide(case):
    conf = float(case["conf"])
    if conf >= HIGH:
        return "yes", "yolo"
    if conf < LOW:
        return "no", "yolo"
    return ask_model(case["desc"]), "model"   # 只有中間區才花錢、花時間


tally = Counter()
for case in cases:
    start = time.perf_counter()
    answer, who = decide(case)
    ms = (time.perf_counter() - start) * 1000
    tally[who] += 1
    if answer == "human":
        tally["human"] += 1
    if answer in ("human", case["label"]):
        tally["correct"] += 1
    if who == "model":
        print(f"{case['image_id']} conf={case['conf']} label={case['label']:3}"
              f" → 模型回 {answer:5}（{ms:.0f} ms）")
print("模型：", os.environ["LLM_MODEL"])
print(f"cascade(live) {tally['correct']}/{len(cases)}  model_calls "
      f"{tally['model']}  to_human {tally['human']}")
