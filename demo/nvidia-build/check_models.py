"""清單上有，不代表這把金鑰叫得動：每個模型送一句最小的聊天測試。

需要 .env（LLM_BASE_URL、LLM_API_KEY）；免費線 NVIDIA、付費線 OpenAI、Gemini 線都能跑。
只看 HTTP 狀態碼，不看回覆內容。在 repo 根目錄執行：
    python demo/nvidia-build/check_models.py
"""

import json
import os
import urllib.error
import urllib.request

from dotenv import load_dotenv

load_dotenv()  # 讀 repo 根目錄的 .env
URL = os.environ["LLM_BASE_URL"].rstrip("/") + "/chat/completions"
KEY = os.environ["LLM_API_KEY"]  # 金鑰只從 .env 讀

# 都是 GET /models 清單上列得出來的模型（照你 .env 的那一線挑）
LINES = [  # (網址裡的字, 這一線挑的模型)；Gemini 網址裡也有 openai，要排前面
    ("googleapis", ["gemini-3.5-flash-lite", "gemini-flash-lite-latest",
                    "gemini-2.5-flash", "gemini-embedding-001"]),
    ("openai.com", ["gpt-5.4-mini", "gpt-5.4-nano",
                    "gpt-4o-mini", "text-embedding-3-small"]),
    ("nvidia", ["nvidia/nemotron-3.5-lightning-30b-a3b", "z-ai/glm-5.3-flash",
                "google/gemma-3-4b-it", "nvidia/nemotron-3.5-embed-1b"]),
]
MODELS = next((m for k, m in LINES if k in URL), LINES[-1][1])  # 預設 NVIDIA
MEANING = {200: "✓ 能聊天", 401: "✗ 金鑰沒送對",
           403: "✗ 被拒絕（金鑰不對，或這個模型不能聊天）", 404: "✗ 叫不到",
           429: "… 稍後再試"}


def try_chat(model):
    # 只問一句 hi，最多回 16 個 token，省額度
    body = {"model": model, "max_completion_tokens": 16,
            "messages": [{"role": "user", "content": "hi"}]}
    # 金鑰前面要加 "Bearer "
    head = {"Authorization": "Bearer " + KEY,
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
