"""選修 E14（實跑）：雲端 → 地端 → 規則版，真的呼叫模型。

- 雲端：.env 的 LLM_BASE_URL、LLM_MODEL、LLM_API_KEY（NVIDIA 免費線）
- 地端：老師 Mac 的 Ollama（OpenAI 相容端點）
    LOCAL_BASE_URL=http://localhost:11434/v1
    LOCAL_MODEL=qwen3:4b-instruct
    LOCAL_API_KEY=ollama（Ollama 不檢查，隨便填）
  沒設 LOCAL_MODEL 或連不上，地端那一格就記「未設定／連不上」，再退到規則版，
  不會編造地端回覆。
只送合成的告警彙整文字，不送個資。回覆和秒數每次可能不同。
紀錄寫到 demo/cloud-fallback/answers_live.jsonl（誰回答的、試了幾次）。
在 repo 根目錄執行：
    python demo/cloud-fallback/run_live.py              # 雲端 timeout 60 秒
    python demo/cloud-fallback/run_live.py 5            # 雲端 timeout 改 5 秒
    python demo/cloud-fallback/run_live.py 60 cloud-down  # 模擬雲端斷線，看地端接手
"""

import os
import sys
from pathlib import Path

from dotenv import load_dotenv

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
from fake_services import start  # noqa: E402
from fallback import NAME, answer, worst_case  # noqa: E402

QUESTION = "彙整本週告警：1 號線 5 次、2 號線 12 次、3 號線 25 次，哪條線最該先處理？一句話回答。"

load_dotenv(".env")
cloud_timeout = float(sys.argv[1]) if len(sys.argv) > 1 else 60.0
cloud_down = len(sys.argv) > 2 and sys.argv[2] == "cloud-down"
local_model = os.environ.get("LOCAL_MODEL", "")
if local_model.startswith("<") or "待定" in local_model:
    local_model = ""                                  # 還沒決定 → 當作未設定
chain = [
    {"who": "cloud", "model": os.environ["LLM_MODEL"],
     "base_url": (start("down") if cloud_down        # 【模擬】雲端斷線
                  else os.environ["LLM_BASE_URL"]),
     "key": os.environ["LLM_API_KEY"], "timeout": cloud_timeout, "retries": 1},
    {"who": "local", "model": local_model,
     "base_url": os.environ.get("LOCAL_BASE_URL", "http://localhost:11434/v1"),
     "key": os.environ.get("LOCAL_API_KEY", "ollama"), "timeout": 30.0,
     "retries": 0},
]
print(f"雲端 timeout {cloud_timeout:g} 秒、重試 1 次"
      + ("｜【模擬】雲端斷線" if cloud_down else ""))
print(f"地端模型：{local_model or '未設定（待定：上 Mac 後確認）'}")
print(f"最壞要等 {worst_case(chain):.1f} 秒才輪到規則版")
row = answer(QUESTION, chain, HERE / "answers_live.jsonl")
tried = "｜".join(f"{NAME[k]}: {','.join(v)}" for k, v in row["tries"].items())
print(f"回答：{NAME[row['who']]}（{row['model']}）｜{row['sec']:.1f} 秒")
print(f"試過 {tried}")
print("回覆：" + " ".join(row["text"].split())[:40])
