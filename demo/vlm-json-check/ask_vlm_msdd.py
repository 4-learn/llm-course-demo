"""選修 E05：同一套嚴格提示詞，改看真實的金屬零件照片（MSDD 測試集）。

E05 原本用合成刮痕圖，qwen3-vl:8b 一律回「看不清楚」；這支換成影像課 Action 3 的
真實照片，量兩件事：
  json_valid：回覆是不是合法的一行 JSON（三個欄位、defect 三選一）
  correct   ：合法而且判對（unknown 不算對，分開數）

資料：MSDD 金屬表面瑕疵（rltjr/metal-surface-defect-v1，CC BY 4.0；
      原始出處 Roboflow Universe msdd-prompt-learning v9）。
      test 分割 150 張、30 個零件，零件和 train 不重疊；標註檔空的＝良品。
下載（約 91 MB，影像課 tools/dataset.py 用的同一份）：
    python -c "from huggingface_hub import snapshot_download as s; s('rltjr/metal-surface-defect-v1', repo_type='dataset', local_dir='msdd')"
在 repo 根目錄執行（MSDD_DIR 指到下載的資料夾）：
    MSDD_DIR=../msdd python demo/vlm-json-check/ask_vlm_msdd.py
需要老師 Mac 的 Ollama（LOCAL_BASE_URL、LOCAL_VLM_MODEL），連不到就停，不編回覆。
逐張結果存到 demo/vlm-json-check/msdd/vlm_e05.json（MSDD_OUT 可改）。回覆每次可能不同。
"""

import base64
import json
import os
import sys
import time
from pathlib import Path

from dotenv import load_dotenv
from openai import APIConnectionError, APIStatusError, OpenAI

KEYS = {"defect", "confidence", "evidence"}       # 規定的三個欄位
ALLOWED = ("yes", "no", "unknown")                # defect 只能三選一
PROMPT = ("你是產品外觀檢查員。看這張金屬零件照片，判斷有沒有外觀瑕疵"
          "（暗點、摺痕、氧化、氣孔、刮痕、污漬都算）。\n"
          "只回一行 JSON，不要加 ``` 或任何其他文字：\n"
          '{"defect": "yes 或 no 或 unknown", '
          '"confidence": 0 到 100 的整數, '
          '"evidence": "圖上的根據（中文）"}\n'
          "看不清楚就填 unknown。")


def check(raw):
    """回覆文字 → yes／no／unknown；不合格式就回 None（不猜）。"""
    try:
        row = json.loads(raw)                     # 文字 → dict
    except json.JSONDecodeError:
        return None                               # 不是 JSON
    if not isinstance(row, dict) or set(row) != KEYS:
        return None                               # 欄位不對
    if row["defect"] not in ALLOWED:
        return None                               # 不在三選一
    return row["defect"]


def test_set(root):
    """MSDD test 分割 → [(圖片路徑, 答案), ...]；標註空的＝良品（no）。"""
    items = []
    for img in sorted((root / "images" / "test").glob("*.jpg")):
        label = root / "labels" / "test" / (img.stem + ".txt")
        items.append((img, "yes" if label.read_text().strip() else "no"))
    return items


load_dotenv(".env")
root = Path(os.environ.get("MSDD_DIR", "msdd"))
items = test_set(root)
if not items:
    sys.exit(f"{root}/images/test 沒有圖：先下載 MSDD，再用 MSDD_DIR 指過去")
base_url = os.environ.get("LOCAL_BASE_URL", "http://localhost:11434/v1")
model = os.environ.get("LOCAL_VLM_MODEL", "")
if not model:
    sys.exit("請在 .env 加上 LOCAL_VLM_MODEL（例如 qwen3-vl:8b）")
client = OpenAI(base_url=base_url, api_key=os.environ.get("LOCAL_API_KEY", "ollama"),
                timeout=300, max_retries=0)

records = []
for img, truth in items:
    url = "data:image/jpeg;base64," + base64.b64encode(img.read_bytes()).decode()
    content = [{"type": "text", "text": PROMPT},
               {"type": "image_url", "image_url": {"url": url}}]
    t0 = time.perf_counter()
    try:
        raw = client.chat.completions.create(
            model=model, messages=[{"role": "user", "content": content}],
        ).choices[0].message.content or ""
    except APIConnectionError:
        sys.exit(f"連不到地端模型，請確認 Ollama 已啟動（{base_url}）")
    except APIStatusError as err:
        sys.exit(f"地端模型回錯誤 {err.status_code}：請確認 {model} 已下載、看得懂圖")
    ms = round((time.perf_counter() - t0) * 1000, 1)
    got = check(raw.strip())                     # None＝不合法
    records.append({"image_id": img.stem, "truth": truth, "pred": got,
                    "ms": ms, "raw": raw.strip()})
    mark = "✓" if got == truth else ("?" if got == "unknown" else "✗")
    print(f"{mark} {img.stem[:20]:20} 答案={truth:3} 回覆={str(got):7} {ms:7.0f} ms")

n = len(records)
valid = sum(r["pred"] is not None for r in records)
unknown = sum(r["pred"] == "unknown" for r in records)
correct = sum(r["pred"] == r["truth"] for r in records)
print(f"共 {n} 張｜json_valid {valid}/{n}｜unknown {unknown}｜correct {correct}/{n}")
out = Path(os.environ.get("MSDD_OUT", "demo/vlm-json-check/msdd")) / "vlm_e05.json"
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(json.dumps({"model": model, "data": "MSDD test（CC BY 4.0）",
                           "prompt": PROMPT, "records": records},
                          ensure_ascii=False, indent=1) + "\n")
print("模型：", model, "｜逐張存到", out)
