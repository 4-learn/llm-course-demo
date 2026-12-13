"""從 Hugging Face 公開 API 抓幾個模型的規格，存成 models.json（不用登入、不用 token）。

抓不到的欄位（例如 gated 模型的 config.json）記成 null，不要猜。
在 repo 根目錄執行（要能連網）：
    python demo/model-card-check/fetch_cards.py
"""

import json
import urllib.error
import urllib.request

MODELS = ["Qwen/Qwen2.5-0.5B-Instruct", "microsoft/Phi-4-mini-instruct",
          "meta-llama/Llama-3.2-1B-Instruct", "CohereLabs/aya-expanse-8b"]
HF = "https://huggingface.co"


def get_json(url):
    # 下載網址內容，當成 JSON 讀進來；被擋（401/403/404）就回傳 None
    try:
        with urllib.request.urlopen(url, timeout=20) as r:
            return json.load(r)
    except urllib.error.HTTPError:
        return None


cards = []
for model_id in MODELS:
    info = get_json(f"{HF}/api/models/{model_id}")
    card = info.get("cardData") or {}
    config = get_json(f"{HF}/{model_id}/resolve/main/config.json")
    cards.append({
        "id": model_id,
        "license": card.get("license"),
        "languages": card.get("language"),
        "params": (info.get("safetensors") or {}).get("total"),
        "gated": info.get("gated"),
        "context": (config or {}).get("max_position_embeddings"),
    })

with open("demo/model-card-check/models.json", "w", encoding="utf-8") as f:
    json.dump(cards, f, ensure_ascii=False, indent=1)
print(f"存了 {len(cards)} 個模型到 demo/model-card-check/models.json")
