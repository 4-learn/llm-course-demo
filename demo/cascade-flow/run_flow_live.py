"""選修 E11（進階）：同一個流程，llm 節點改成真的問模型（需要 .env）。

【模擬】送出去的是 five.csv 的「合成文字描述」，不是圖片——所以這不是 VLM。
/detect 的 conf：沒設 DETECT_URL 用模擬值，設了就問影像課的 YOLO；
只有走到 llm 節點的圖才會呼叫模型。
在 repo 根目錄執行：
    python demo/cascade-flow/run_flow_live.py
回覆每次可能不同。
"""

import os
import sys
import time
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI

sys.path.insert(0, str(Path(__file__).parent))
from flow_engine import load_cases, load_flow, run  # noqa: E402

load_dotenv(".env")
client = OpenAI(api_key=os.environ["LLM_API_KEY"],
                base_url=os.environ["LLM_BASE_URL"])
PROMPT = ("你是產品外觀檢查員。根據描述判斷螺帽有沒有瑕疵。"
          "只回一個詞：yes、no 或 unknown（真的無法判斷時）。\n描述：")
calls = []


def ask_model(case):
    """llm 節點：問模型；回覆不是 yes/no 就當 unknown（之後送人工）。"""
    t0 = time.perf_counter()
    reply = client.chat.completions.create(
        model=os.environ["LLM_MODEL"],
        messages=[{"role": "user", "content": PROMPT + case["desc"]}],
        max_completion_tokens=4096,
    ).choices[0].message.content or ""
    calls.append((case["image_id"], (time.perf_counter() - t0) * 1000))
    word = reply.strip().lower().strip(".。")
    return word if word in ("yes", "no") else "unknown"


flow = load_flow()
for case in load_cases():
    answer, path = run(flow, case, ask=ask_model)
    print(f"{case['image_id']} conf={case['conf']} → {answer:5} "
          f"| 經過 {len(path)} 個節點")
print("模型：", os.environ["LLM_MODEL"])
print("呼叫模型：", [f"{i} {ms:.0f} ms" for i, ms in calls])
