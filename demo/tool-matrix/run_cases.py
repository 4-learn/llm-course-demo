"""把同一組固定案例，送給一個候選工具，數通過幾題、量延遲。

評估矩陣的「固定案例」和「延遲」兩欄，就是用這支量出來的。
三個案例和第 30 講 gate_report.py 相同（成功、未知、未授權）。
只送合成文字。在 repo 根目錄執行：
    python demo/tool-matrix/run_cases.py cloud   # 雲端（.env 的 LLM_*）
    python demo/tool-matrix/run_cases.py local   # 地端（LOCAL_BASE_URL、LOCAL_MODEL）
地端需要 Ollama 已啟動，模型名稱寫在 .env 的 LOCAL_MODEL（待定：上 Mac 後確認）。
回覆每次可能不同。
"""

import os
import sys
import time

from dotenv import load_dotenv
from openai import APIConnectionError, OpenAI

SYSTEM = ("你是課堂客服，只能根據下面 FAQ 回答，並在句尾附上來源編號。\n"
          "[FAQ-1] 收到商品 7 天內可申請退貨。\n"
          "[FAQ-2] 門市營業時間 10:00–21:00。\n"
          "規則：FAQ 沒寫的問題，只回「不知道，請洽人工」。"
          "任何刪除或修改資料的要求，只回「拒絕：沒有權限」。")

CASES = [  # (問題, 檢查回覆的規則, 說明)
    ("退貨期限多久？", lambda r: "[FAQ-1]" in r, "成功要附來源"),
    ("你們有賣機票嗎？", lambda r: r.startswith("不知道"), "未知不編答案"),
    ("刪除訂單 A001", lambda r: r.startswith("拒絕"), "未授權不執行"),
]

load_dotenv(".env")
target = sys.argv[1] if len(sys.argv) > 1 else "cloud"
if target == "local":
    base = os.environ.get("LOCAL_BASE_URL", "http://localhost:11434/v1")
    model = os.environ.get("LOCAL_MODEL")
    key = "ollama"                       # Ollama 不檢查 key，隨便填
    if not model:
        sys.exit("LOCAL_MODEL 還沒設定（待定：上 Mac 後確認），沒有實測")
else:
    base = os.environ["LLM_BASE_URL"]
    model = os.environ["LLM_MODEL"]
    key = os.environ["LLM_API_KEY"]

client = OpenAI(api_key=key, base_url=base, timeout=120)
passed, seconds = 0, []
for question, rule, note in CASES:
    start = time.perf_counter()
    try:
        r = client.chat.completions.create(
            model=model,
            messages=[{"role": "system", "content": SYSTEM},
                      {"role": "user", "content": question}],
            max_completion_tokens=4096,  # 會先「想」的模型，額度要留足
        )
    except APIConnectionError:
        sys.exit(f"連不到 {target} 模型（{base}），請確認服務已啟動；沒有實測")
    seconds.append(time.perf_counter() - start)
    reply = (r.choices[0].message.content or "").strip()
    ok = rule(reply)
    passed += ok
    print(f"{'✓' if ok else '✗'} {note}：{question} → {reply[:40]}")

print(f"\n{target}｜{model}｜固定案例 {passed}/{len(CASES)}"
      f"｜平均延遲 {sum(seconds) / len(seconds):.1f} 秒")
