"""第一次呼叫 LLM API，把回應拆開看：回答、停止原因、token 用在哪。

和 hello_llm.py 送同一句話，多印出 finish_reason 與 token 明細。
需要 .env（參考 .env.example）。在 repo 根目錄執行：
    python demo/first-llm-api/hello_steps.py
"""

import os

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()  # 讀 .env 的三個設定
client = OpenAI(api_key=os.environ["LLM_API_KEY"],
                base_url=os.environ["LLM_BASE_URL"])
ask = {"role": "user", "content": "請用一句繁體中文問候。"}
resp = client.chat.completions.create(  # 送出，等回應
    model=os.environ["LLM_MODEL"],
    messages=[ask],
    max_completion_tokens=4096)  # 回覆最多幾個 token
choice = resp.choices[0]             # 第一個候選回答
print("回答：", choice.message.content)    # 看得到的字
print("停止原因：", choice.finish_reason)  # stop＝講完
u = resp.usage                       # token 帳單
detail = u.completion_tokens_details      # 有些家（例如 Gemini）不回這欄
think = detail.reasoning_tokens if detail else 0  # 沒有就當 0
print("提問：", u.prompt_tokens, "回答：", u.completion_tokens)
print("其中思考：", think, "合計：", u.total_tokens)
