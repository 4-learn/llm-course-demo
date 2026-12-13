"""把同一份固定案例拿去考模型：數字母（需要 .env）。

只送合成的英文單字。回覆每次可能不同，所以跑 3 輪看分數穩不穩。
在 repo 根目錄執行：
    python demo/exact-match-evaluation/eval_llm.py
"""

import os

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv(".env")
client = OpenAI(api_key=os.environ["LLM_API_KEY"],
                base_url=os.environ["LLM_BASE_URL"])

CASES = [
    ("strawberry", "r", 3),
    ("banana", "a", 3),
    ("apple", "p", 2),
    ("kiwi", "z", 0),
    ("Strawberry", "r", 3),
    ("", "r", 0),
    ("Rr", "r", 2),
    ("Banana", "A", 3),
]


def ask(text, char):
    prompt = (f"字串 {text!r} 裡有幾個字母 {char!r}？不分大小寫。"
              "只回一個阿拉伯數字，不要其他文字。")
    reply = client.chat.completions.create(
        model=os.environ["LLM_MODEL"],
        messages=[{"role": "user", "content": prompt}],
        max_completion_tokens=4096,
    ).choices[0].message.content or ""
    return reply.strip()


for round_no in (1, 2, 3):
    fails = []
    for text, char, expected in CASES:
        got = ask(text, char)
        if got != str(expected):
            fails.append(f"{text!r}/{char}: 預期 {expected}，回 {got!r}")
    score = len(CASES) - len(fails)
    print(f"第 {round_no} 輪: {score}/{len(CASES)}", "；".join(fails))
