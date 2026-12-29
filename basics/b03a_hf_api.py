"""basics/b03a_hf_api.py：最小範例。

用 requests 向 Hugging Face 的公開 API 要一個模型的資料（不用帳號、不用金鑰）。
在 repo 根目錄執行（要連網）：
    python basics/b03a_hf_api.py
"""

import requests

url = "https://huggingface.co/api/models/Qwen/Qwen2.5-0.5B-Instruct"

r = requests.get(url, timeout=30)    # 向網址要資料，最多等 30 秒
print("1.", r.status_code)           # 200 代表成功
info = r.json()                      # 回來的 JSON 文字 → dict
print("2.", type(info))
print("3.", info["id"])              # 模型 ID
print("4.", info["cardData"]["license"])     # 授權
print("5.", info["safetensors"]["total"])    # 參數量
