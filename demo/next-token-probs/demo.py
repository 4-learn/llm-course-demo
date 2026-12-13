"""看模型對「下一個 token」的前 5 名機率（老師示範；要有 .env 才能跑）。

只送合成句子。回覆每次可能不同。
在 repo 根目錄執行：
    python demo/next-token-probs/demo.py
    python demo/next-token-probs/demo.py "我 喜歡"
"""

import math
import os
import sys

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv(".env")  # 從 repo 根目錄的 .env 讀金鑰，不印出來
client = OpenAI(api_key=os.environ["LLM_API_KEY"],
                base_url=os.environ["LLM_BASE_URL"])

# 沒給參數就用兩句範例；也可以 python ... "你的句子"
prompts = sys.argv[1:] or ["外面在下雨，我拿了", "我要拍雨景，我拿了"]

for text in prompts:
    response = client.chat.completions.create(
        model=os.environ["LLM_MODEL"],
        messages=[{"role": "user",
                   "content": "只輸出接下去的幾個字，不要解釋。句子：" + text}],
        max_tokens=8,
        temperature=0,
        logprobs=True,      # 要模型回傳每個 token 的機率
        top_logprobs=5,     # 每一步列出前 5 名候選
        # 這個模型預設會先「思考」；關掉才看得到第一個字的候選
        extra_body={"chat_template_kwargs": {"enable_thinking": False}},
    )
    first = response.choices[0].logprobs.content[0]
    print(f"前文：{text}")
    print(f"模型接：{response.choices[0].message.content}")
    for cand in first.top_logprobs:
        piece = bytes(cand.bytes or [])
        label = piece.decode("utf-8", errors="replace")
        if "\ufffd" in label:
            label = "（半個字）"  # 一個中文字被切成好幾個 token
        prob = math.exp(cand.logprob)  # logprob 換回機率
        print(f"  {label}\t{prob:.2f}\t" + "█" * round(prob * 20))
    print()
