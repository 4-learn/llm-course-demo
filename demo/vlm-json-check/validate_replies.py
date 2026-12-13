"""E06：把 6 種 VLM 回覆交給 VLMAnswer 驗證，不合法的一律當 unknown（離線，不需要 .env）。

回覆是「模擬」的：這台備課機器沒有 GPU，沒有實跑地端 VLM。
換成真的 VLM 時，只要把 replies 換成模型回傳的文字。
在 repo 根目錄執行：
    python demo/vlm-json-check/validate_replies.py
"""

from vlm_schema import to_label

# (編號, 模擬的 VLM 回覆)：正常 1 種＋各種不合法 5 種
replies = [
    ("R1", '{"defect": "yes", "confidence": 88, "evidence": "中央有裂紋"}'),
    ("R2", '看起來好像有一點刮痕'),
    ("R3", '{"defect": "maybe", "confidence": 60, "evidence": "不確定"}'),
    ("R4", '{"defect": "yes", "confidence": 150, "evidence": "很明顯"}'),
    ("R5", '{"defect": "yes", "confidence": 70, "evidence": ""}'),
    ("R6", '```json\n{"defect": "no", "confidence": 95, "evidence": "平整"}\n```'),
]

count = {}
for name, raw in replies:
    label, why = to_label(raw)                  # 驗證，不合法 → unknown
    count[label] = count.get(label, 0) + 1      # 數每種標籤幾個
    print(f"{name}  {label:8} {why}")
print("合計：", count)
