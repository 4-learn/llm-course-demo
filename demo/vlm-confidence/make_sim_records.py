"""選修 E09：產生「模擬」的 VLM 紀錄，給 calibration_bins.py 練習分箱（只用標準函式庫）。

注意：這不是 VLM 的回覆！是用亂數做出來的假紀錄，
而且「故意」設定成過度自信（自報分數比真正答對的機率高 5～20 分），
只用來練習「分箱、算正確率、畫可靠度圖」的方法。
真的 VLM 紀錄要在 Mac 上跑 ask_vlm_confidence.py 才拿得到（待實測）。
種子固定，每次結果一樣。在 repo 根目錄執行：
    python demo/vlm-confidence/make_sim_records.py
"""

import json
import random

random.seed(9)                                  # 固定種子：每次都一樣
records = []
for i in range(200):
    hard = i % 2 == 1                           # 一半是「難判斷」的圖
    if hard:
        p = random.uniform(0.45, 0.80)          # 真正答對的機率
    else:
        p = random.uniform(0.85, 0.99)
    correct = random.random() < p               # 擲骰子決定這題對不對
    conf = min(100, round(p * 100 + random.uniform(5, 20)))  # 故意報高
    records.append({"id": f"sim{i:03}", "hard": hard,
                    "confidence": conf, "correct": correct})

out = "demo/vlm-confidence/sim_records.json"
with open(out, "w", encoding="utf-8") as f:
    json.dump(records, f, ensure_ascii=False, indent=1)
print(f"寫出 {out}：{len(records)} 筆（模擬，不是 VLM 回覆）")
