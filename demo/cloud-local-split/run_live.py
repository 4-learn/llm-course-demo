"""選修 E12（進階）：分流之後真的呼叫模型——雲端走 .env 的 LLM_*，地端走 LOCAL_*。

- 雲端那條路：NVIDIA 免費線（.env 的 LLM_BASE_URL、LLM_MODEL、LLM_API_KEY）。
  只會送到「彙整、不急」的合成請求，沒有圖片、沒有個資。
- 地端那條路：老師 Mac 上的 Ollama（OpenAI 相容端點）
    LOCAL_BASE_URL=http://localhost:11434/v1
    LOCAL_MODEL=qwen3:4b-instruct
    LOCAL_API_KEY=ollama（Ollama 不檢查，隨便填）
  沒設 LOCAL_MODEL 或連不上，就印出原因、標【待實測】，不編造回覆。
  有附圖片的請求，這裡只送文字；真的看圖要換 LOCAL_VLM_MODEL（見 E05）。
資料是 requests.jsonl 的 8 筆合成請求（【模擬】）。回覆每次可能不同。
在 repo 根目錄執行：
    python demo/cloud-local-split/run_live.py          # 8 筆全部
    python demo/cloud-local-split/run_live.py cloud    # 只跑雲端那幾筆
"""

import os
import sys
import time
from pathlib import Path

from dotenv import load_dotenv
from openai import APIConnectionError, OpenAI

sys.path.insert(0, str(Path(__file__).parent))
from route import load_requests  # noqa: E402
from split_flow import load_flow, run  # noqa: E402

load_dotenv(".env")
ROLE = {  # 兩條路的角色分工不一樣，提示詞也不一樣
    "local": "你是產線值班助理。用 2 句話內給第一步處置，不要長篇大論。",
    "cloud": "你是產線改善顧問。根據資料，用 3 點條列寫出結論與建議，每點一句。",
}


def provider(route):
    """回傳 (client, 模型名)；地端沒設定好就回 (None, 原因)。"""
    if route == "cloud":
        return (OpenAI(api_key=os.environ["LLM_API_KEY"],
                       base_url=os.environ["LLM_BASE_URL"], timeout=120),
                os.environ["LLM_MODEL"])
    model = os.environ.get("LOCAL_MODEL", "")
    if not model or model.startswith("<"):
        return None, "LOCAL_MODEL 還沒設定（待定：上 Mac 後確認）"
    return (OpenAI(api_key=os.environ.get("LOCAL_API_KEY", "ollama"),
                   base_url=os.environ.get("LOCAL_BASE_URL",
                                           "http://localhost:11434/v1"),
                   timeout=60), model)


def ask(route, req):
    client, model = provider(route)
    if client is None:                           # 地端還沒設定
        return f"【待實測】{model}"
    t0 = time.perf_counter()
    try:
        reply = client.chat.completions.create(
            model=model,
            messages=[{"role": "system", "content": ROLE[route]},
                      {"role": "user", "content": req["text"]}],
            max_completion_tokens=4096,          # 會先「想」的模型，額度留足
        ).choices[0].message.content or ""
    except APIConnectionError:                   # Ollama 沒開
        return "【待實測】連不到地端模型，請確認 Ollama 已啟動"
    sec = time.perf_counter() - t0
    used.add(model)
    return f"{sec:4.1f} 秒｜" + " ".join(reply.split())[:30] + "…"


used = set()                                     # 這次用到的模型
only = sys.argv[1] if len(sys.argv) > 1 else None
flow = load_flow()
for req in load_requests():
    route_to = run(flow, req)[0]                 # 先分流，不呼叫
    if only and route_to != only:
        continue
    _, reply, _ = run(flow, req, ask=ask)        # 再真的呼叫
    print(f"{req['id']} {'地端' if route_to == 'local' else '雲端'}｜{reply}")
print("模型：", sorted(used) or "（沒有呼叫）")
