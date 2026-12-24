"""第 13 講 workshop（壞掉的版本，只壞一個地方）：客訴內容有客人個資，只准送「這台電腦」上的模型摘要。

送出前先檢查 base_url 在不在本機名單；不在就拒絕，一個字都不送出去。
在本機名單裡，才用 OpenAI SDK（和第 05 講一樣）呼叫 Ollama。
客訴內容是合成資料。要先開著 Ollama、已下載 qwen3:4b-instruct：
    python corpses/l13/local_summary.py
"""
from openai import APIConnectionError, OpenAI

ALLOWED = {"http://127.0.0.1:11434",      # 本機名單：只連回這台電腦
           "http://localhost:11434"}
MODEL = "qwen3:4b-instruct"
COMPLAINT = ("客人王小明（0912-345-678）說：訂單 A001 的鋼琴椅"
             "少寄一支椅腳，已經等三天沒人回。")


def summarize(base_url, text):
    if base_url not in ALLOWED:           # ① 送出前先把關
        return "拒絕：不在本機名單，不送出"
    client = OpenAI(base_url=base_url,
                    api_key="ollama",     # 本機不檢查金鑰，隨便填
                    max_retries=0)        # 連不上就直接回報，不重試
    try:
        r = client.chat.completions.create(   # ② 和第 05 講同一套寫法
            model=MODEL,
            messages=[{"role": "user",
                       "content": "用一句話摘要這則客訴：" + text}])
    except APIConnectionError:            # ③ 網址對，但 Ollama 沒開
        return "連不上：這台電腦的 Ollama 沒有開"
    return r.choices[0].message.content


for url in ["http://127.0.0.1:11434/v1",           # 本機
            "http://192.168.1.20:11434/v1",        # 區網另一台
            "https://integrate.api.nvidia.com/v1"]:  # 雲端
    print(url)
    print("  →", summarize(url, COMPLAINT))
