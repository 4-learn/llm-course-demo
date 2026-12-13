"""選修 E13：把一週告警交給雲端模型，寫 3 條改善建議，再用程式檢查數字。

兩種交法（比較角色分工）：
    stats：程式先算好 stats.json，模型只負責「寫建議」
    raw  ：把 129 列原始 CSV 直接丟給模型，叫它自己數
回覆存成 reply_<模式>.txt，接著用 check_numbers.py 的 check() 查數字。
只送合成資料（make_week.py 產生，模擬），不送現場資料或個資。
需要 .env（LLM_BASE_URL、LLM_API_KEY、LLM_MODEL）。回覆每次可能不同。
在 repo 根目錄執行：
    python demo/weekly-report/ask_cloud.py stats
    python demo/weekly-report/ask_cloud.py raw
"""

import json
import os
import sys
from pathlib import Path

from dotenv import load_dotenv
from openai import APIConnectionError, OpenAI

sys.path.insert(0, str(Path(__file__).parent))
from check_numbers import check, numbers_in  # noqa: E402

HERE = Path(__file__).parent
RULES = ("你是工廠的品質工程師。寫 3 條下週的改善建議，每條一行、30 字內，"
         "用繁體中文。每條都要引用一個數字當根據。"
         "{rule}不要加標題、不要加前言。")

mode = sys.argv[1] if len(sys.argv) > 1 else "stats"
stats = json.loads((HERE / "stats.json").read_text(encoding="utf-8"))
if mode == "stats":
    rule = "只能使用下面統計表裡出現的數字，不要自己計算百分比或平均。"
    data = json.dumps(stats, ensure_ascii=False)          # 約 400 字
else:
    rule = "請自己從紀錄裡數出需要的數字。"
    data = (HERE / "alerts_week.csv").read_text(encoding="utf-8")  # 129 列

load_dotenv(".env")
client = OpenAI(api_key=os.environ["LLM_API_KEY"],
                base_url=os.environ["LLM_BASE_URL"], timeout=120)
try:
    resp = client.chat.completions.create(
        model=os.environ["LLM_MODEL"],
        messages=[{"role": "system", "content": RULES.format(rule=rule)},
                  {"role": "user", "content": "一週告警：\n" + data}],
        max_completion_tokens=16384,     # 會先「想」的模型，額度要留足
    )
except APIConnectionError:
    sys.exit("連不到雲端模型，請檢查網路與 .env 的 LLM_BASE_URL；沒有回覆")

reply = (resp.choices[0].message.content or "").strip()
if not reply:
    sys.exit("模型沒有回傳可見回答（finish_reason="
             f"{resp.choices[0].finish_reason}），請重跑")
(HERE / f"reply_{mode}.txt").write_text(reply + "\n", encoding="utf-8")

print(f"== {mode} 模式｜{os.environ['LLM_MODEL']}｜送出 {len(data)} 字")
print(reply)
bad = check(reply, stats)
print(f"-- 建議裡 {len(numbers_in(reply))} 個數字，查不到的：",
      [f"{n:g}" for n, _ in bad] or "無")
print("✓ 可以交出去" if not bad else "✗ 有數字對不上，退回")
