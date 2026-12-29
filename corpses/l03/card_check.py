"""這具壞了：corpses/l03/card_check.py

只壞一個地方。修好後，輸出要和 demo/model-card-check/card_check.py 一樣。
要連網。在 repo 根目錄執行：
    python corpses/l03/card_check.py
"""

import requests

HF = "https://huggingface.co"
MODELS = ["Qwen/Qwen2.5-0.5B-Instruct", "microsoft/Phi-4-mini-instruct",
          "meta-llama/Llama-3.2-1B-Instruct", "CohereLabs/aya-expanse-8b"]
OK = ["apache-2.0", "mit"]  # 寬鬆授權：可商用，但要保留授權聲明

for model_id in MODELS:
    print(model_id)
    r = requests.get(HF + "/api/models/" + model_id, timeout=30)   # ① 問 API
    if r.status_code != 200:
        print(f"  ✗ 查不到（HTTP {r.status_code}）")
    else:
        info = r.json()                          # ② JSON → dict
        card = info["cardData"]
        size_b = info["safetensors"]["total"] / 1e6   # 參數量換成 B（十億）
        laptop = "筆電可試" if size_b <= 4 else "太大"  # 課堂粗估
        zh = "zh" in card.get("language", [])    # 標籤有沒有中文
        if card["license"] in OK:
            lic = "可商用"
        elif "nc" in card["license"]:             # nc = NonCommercial
            lic = "不可商用"
        else:
            lic = "自訂授權，要讀條款"
        # ③ 上下文寫在 config.json；gated（要同意條款）的模型會被擋
        c = requests.get(HF + "/" + model_id + "/resolve/main/config.json", timeout=30)
        if c.status_code == 200:
            context = c.json()["max_position_embeddings"]
        else:
            context = f"未找到（HTTP {c.status_code}，要登入）"
        print(f"  {size_b:.1f}B（{laptop}）｜{card['license']} → {lic}")
        print(f"  中文標籤：{'有' if zh else '沒寫'}｜gated：{info['gated']}｜上下文：{context}")
