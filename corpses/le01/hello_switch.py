"""選修 E01 workshop（只壞一個地方）：同一支程式，只換設定檔，就從雲端換到地端模型（Ollama）。

和第 05 講 demo/first-llm-api/hello_llm.py 送同一句話，多做三件事：
  1. 先印出這次要連去哪裡（本機／外部）和模型名稱（不印金鑰）
  2. 用 time.perf_counter() 量這一次花了幾秒
  3. 連不到、模型名稱不對、金鑰不對時，印一句白話就停，不假造回覆
在 repo 根目錄執行：
    （修好後輸出要和 demo/local-switch/hello_switch.py 一樣）
    python corpses/le01/hello_switch.py demo/local-switch/env.local.example
"""

import os
import sys
import time
from urllib.parse import urlparse

from dotenv import dotenv_values
from openai import (APIConnectionError, APITimeoutError,
                    AuthenticationError, NotFoundError, OpenAI)

LOCAL = {"127.0.0.1", "localhost", "::1"}   # loopback：只連回自己
ASK = {"role": "user", "content": "請用一句繁體中文問候。"}  # 和第 05 講同一句

path = sys.argv[1] if len(sys.argv) > 1 else ".env"
cfg = dotenv_values(path)          # 只讀這一個檔，變成 dict
base = os.environ.get("LLM_BASE_URL",
                      "https://integrate.api.nvidia.com/v1")
model = cfg.get("LLM_MODEL", "")
host = urlparse(base).hostname     # 拆出主機
print(f"設定檔：{path}")
print(f"端點：{host}（{'本機' if host in LOCAL else '外部'}）")
print(f"模型：{model}")

client = OpenAI(
    api_key=cfg.get("LLM_API_KEY") or "ollama",  # Ollama 不檢查金鑰
    base_url=base,
    timeout=60,       # 最多等 60 秒
    max_retries=0,    # 失敗不重試，馬上告訴你
)
start = time.perf_counter()        # 按下碼錶
try:
    resp = client.chat.completions.create(
        model=model,
        messages=[ASK],
        max_completion_tokens=4096,
    )
except APITimeoutError:
    sys.exit(f"等超過 60 秒沒回應（{base}）")
except APIConnectionError:
    sys.exit(f"連不到模型服務（{base}），請確認 Ollama 已啟動")
except NotFoundError:
    sys.exit(f"找不到模型 {model}：名稱打錯，或 Mac 上還沒下載")
except AuthenticationError:
    sys.exit("金鑰不對（401）：檢查 LLM_API_KEY")
sec = time.perf_counter() - start  # 停下碼錶

print("回答：", resp.choices[0].message.content or "（沒有可見回答）")
tokens = resp.usage.total_tokens    # token 帳單
print(f"耗時：{sec:.1f} 秒｜用掉 token：{tokens}")
