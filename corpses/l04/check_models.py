"""這具壞了：corpses/l04/check_models.py

只壞一個地方。修好後，輸出要和 demo/nvidia-build/check_models.py 一樣。

需要 .env（LLM_BASE_URL、LLM_API_KEY，免費線 nvapi- 金鑰）。
只看 HTTP 狀態碼，不看回覆內容。在 repo 根目錄執行：
    python corpses/l04/check_models.py
"""

import json
import os
import urllib.error
import urllib.request

from dotenv import load_dotenv

load_dotenv()  # 讀 repo 根目錄的 .env
URL = os.environ["LLM_BASE_URL"] + "/chat/completions"
KEY = os.environ["LLM_API_KEY"]  # 金鑰只從 .env 讀

# 都是 GET /models 清單上列得出來的模型
MODELS = ["nvidia/nemotron-3.5-lightning-30b-a3b",
          "z-ai/glm-5.3-flash",
          "google/gemma-3-4b-it",
          "nvidia/nemotron-3.5-embed-1b"]
MEANING = {200: "✓ 能聊天", 401: "✗ 金鑰沒送對",
           403: "✗ 金鑰不對", 404: "✗ 叫不到",
           429: "… 稍後再試"}


def try_chat(model):
    # 只問一句 hi，最多回 16 個 token，省額度
    body = {"model": model, "max_completion_tokens": 16,
            "messages": [{"role": "user", "content": "hi"}]}
    # 金鑰前面要加 "Bearer "
    head = {"Authorization": KEY,
            "Content-Type": "application/json"}
    data = json.dumps(body).encode()  # dict → 文字 → 位元組
    req = urllib.request.Request(URL, data, head)
    try:
        with urllib.request.urlopen(req, timeout=90) as r:
            return r.status   # 成功：200
    except urllib.error.HTTPError as e:
        return e.code         # 失敗：401、404…


for model in MODELS:            # 清單上挑 4 個
    code = try_chat(model)      # 每個都真的叫一次
    print(code, MEANING.get(code, "? 其他"), model)
