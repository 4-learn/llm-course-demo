"""這具壞了：corpses/le05b/check_replies.py

只壞一個地方。修好後，輸出要和 demo/vlm-json-check/check_replies.py 一樣。
檢查 6 張圖的 VLM 回覆：JSON 合不合法、答對幾張（離線，不需要 .env）。

回覆是「模擬」的：這台備課機器沒有 GPU，沒有實跑地端 VLM。
換成真的 VLM 時，只要把 replies 換成模型回傳的文字。
在 repo 根目錄執行：
    python corpses/le05b/check_replies.py
"""

import json

ALLOWED = ("yes", "no")  # defect 只能三選一

# (圖檔, 正確答案, 模擬的 VLM 回覆)
cases = [
    ("normal_1.png", "no", '{"defect":"no","evidence":"表面平整"}'),
    ("normal_2.png", "no", '{"defect":"yes","evidence":"左上有刮痕"}'),
    ("crack_1.png", "yes", '{"defect":"yes","evidence":"中央有裂紋"}'),
    ("crack_2.png", "yes", '```json\n{"defect":"yes"}\n```'),
    ("blur_1.png", "unknown", '{"defect":"unknown","evidence":"影像失焦"}'),
    ("cat_1.png", "unknown", '{"defect":"maybe","evidence":"是一隻貓"}'),
]


def check(raw):
    try:
        row = json.loads(raw)            # 文字 → dict
    except json.JSONDecodeError:
        return None                      # 不是 JSON
    if set(row) != {"defect", "evidence"}:
        return None                      # 欄位不對
    if row["defect"] not in ALLOWED:
        return None                      # 值不在三選一
    return row["defect"]


valid = correct = 0
for name, label, raw in cases:
    got = check(raw)
    valid += got is not None
    correct += got == label
    mark = "✓" if got == label else "✗"
    print(f"{mark} {name:13} 答案={label:7} 回覆={got}")
print(f"json_valid: {valid}/6")
print(f"correct: {correct}/6")
