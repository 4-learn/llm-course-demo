"""選修 E01 最小範例：同一段程式，換一份設定就換一個模型服務。

dotenv_values 把「.env 格式的文字」讀成 dict。這裡用三份寫死的設定
（不讀真的 .env、不連網），看程式會把請求送去哪裡。
trycloudflare 那一個是示意網址，上課以老師給的為準。
在 repo 根目錄執行：
    python basics/be01_env_switch.py
"""

from io import StringIO
from urllib.parse import urlparse

from dotenv import dotenv_values

LOCAL = {"127.0.0.1", "localhost", "::1"}  # 只連回自己
CONFIGS = {   # 三份設定，都是 .env 的格式
    "雲端": "LLM_BASE_URL=https://integrate.api.nvidia.com/v1",
    "地端": "LLM_BASE_URL=http://localhost:11434/v1",
    "上課": "LLM_BASE_URL=https://abc-xyz.trycloudflare.com/v1",
}

for name, text in CONFIGS.items():
    cfg = dotenv_values(stream=StringIO(text))  # 文字 → dict
    host = urlparse(cfg["LLM_BASE_URL"]).hostname  # 拆主機
    where = "本機" if host in LOCAL else "送出這台"
    print(f"{name}：{host:<26} {where}")

# 同一個 key 寫了兩次：後面那一行贏
two = "LLM_MODEL=a\nLLM_MODEL=b"
dup = dotenv_values(stream=StringIO(two))  # 文字 → dict
print("重複寫兩次：", dup["LLM_MODEL"])
