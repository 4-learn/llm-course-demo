"""選修 E03：離線跑一遍「程式關卡」——同一筆告警，6 種手寫回覆。

回覆是手寫範例（不是模型回的），用來確認白名單、格式檢查、退回保底都會動。
不呼叫模型、不連網，只用標準函式庫。在 repo 根目錄執行：
    python demo/alert-first-step/check_replies.py
"""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from rules import check_reply, fallback  # noqa: E402

alert = {"alert_id": "A002", "camera": "cam-2", "kind": "crack",
         "conf": 0.97, "count": 5}               # 和 alerts.jsonl 第 2 筆同
REPLIES = [                                       # 手寫範例
    '{"message": "cam-2 連續 5 張裂紋 0.97", "action": "hold_batch"}',
    '```json\n{"message": "cam-2 裂紋", "action": "hold_batch"}\n```',
    '{"message": "cam-2 裂紋，建議停線", "action": "stop_line"}',
    '{"message": "cam-2 裂紋", "action": "notify"}',
    '{"message": "偵測到裂紋，請處理", "action": "hold_batch"}',
    '{"action": "recheck_image"}',
]

for text in REPLIES:
    ok, why = check_reply(text, alert)
    final = ok or fallback(alert, why)            # 不合格 → 保底
    mark = "✓" if ok else "↩"
    print(f"{mark} {final['action']:13} {why or '合格'}")
print("保底通知：", json.dumps(fallback(alert, "示範"), ensure_ascii=False))
