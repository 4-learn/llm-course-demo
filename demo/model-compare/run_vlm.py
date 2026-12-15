"""選修 E07：同一組測試圖交給 VLM（看圖模型）判 yes／no，記下延遲和原始回覆。

這一半要在老師的 Mac（Ollama 或其他 OpenAI 相容端點）上跑，備課機跑不了。
.env 要有（模型名上 Mac 後再確認，不要自己亂填）：
    LOCAL_BASE_URL=http://localhost:11434/v1
    LOCAL_VLM_MODEL=qwen3-vl:8b
圖片轉成 data URL 送出（E05），回覆用 E06 的 to_label 驗證，不合法一律 unknown。
連不到端點就停下來說清楚，不會編回覆。結果寫到 demo/model-compare/out/vlm.json。
需要 openai、python-dotenv、pydantic。在 repo 根目錄執行：
    python demo/model-compare/run_vlm.py
"""

import base64
import json
import os
import sys
import time
from pathlib import Path

from dotenv import load_dotenv
from openai import APIConnectionError, OpenAI

sys.path.append("demo/model-compare")          # testset.py（照抄就好）
sys.path.append("demo/vlm-json-check")         # E06 的 to_label
from testset import test_images                # noqa: E402
from vlm_schema import to_label                # noqa: E402

OUT = Path(os.environ.get("COMPARE_OUT", "demo/model-compare/out")) / "vlm.json"   # COMPARE_OUT 可改資料夾
PROMPT = """你是產品外觀檢查員。看這張金屬零件照片，判斷有沒有瑕疵。
只回一行 JSON，不要加 ``` 或其他文字：
{"defect": "yes|no|unknown", "confidence": 0到100的整數, "evidence": "看到什麼"}
沒把握就填 unknown。"""


def data_url(path):
    kind = "png" if path.suffix.lower() == ".png" else "jpeg"
    b64 = base64.b64encode(path.read_bytes()).decode()   # 圖 → 文字
    return f"data:image/{kind};base64,{b64}"


def ask_vlm(client, model, path):
    content = [{"type": "text", "text": PROMPT},
               {"type": "image_url", "image_url": {"url": data_url(path)}}]
    t0 = time.perf_counter()
    reply = client.chat.completions.create(
        model=model, messages=[{"role": "user", "content": content}],
    ).choices[0].message.content or ""
    ms = (time.perf_counter() - t0) * 1000
    pred, _ = to_label(reply.strip())                    # 不合法 → unknown
    return pred, round(ms, 1), reply.strip()


load_dotenv(".env")
base = os.environ.get("LOCAL_BASE_URL", "http://localhost:11434/v1")
model = os.environ.get("LOCAL_VLM_MODEL", "")
if not model or model.startswith("<"):
    print("還沒設 LOCAL_VLM_MODEL（例如 qwen3-vl:8b），先不跑")
    sys.exit(1)
client = OpenAI(base_url=base, api_key=os.environ.get("LOCAL_API_KEY", "ollama"),
                timeout=180, max_retries=0)

records = []
for path, truth in test_images():
    try:
        pred, ms, raw = ask_vlm(client, model, path)
    except APIConnectionError:
        print(f"連不到地端模型（{base}），請確認 Ollama 已啟動")
        sys.exit(1)
    records.append({"image_id": path.stem, "truth": truth,
                    "pred": pred, "ms": ms, "raw": raw})
    print(f"{path.stem[:17]:17} 答案={truth:3} vlm={pred:7} {ms:7.0f} ms")

OUT.parent.mkdir(exist_ok=True)
OUT.write_text(json.dumps({"source": f"{model} @ {base}", "model": model,
                           "records": records}, ensure_ascii=False, indent=1) + "\n")
print("存到", OUT)
