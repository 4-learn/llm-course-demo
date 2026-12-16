"""選修 E03 最小範例：模型「建議」的動作，先對照白名單，不合格就退回保底動作。

白名單用 set（集合）：只問「在不在裡面」，又快又不會被半個字騙過。
不呼叫模型、不連網，只用標準函式庫。在 repo 根目錄執行：
    python basics/be03_allowlist_check.py
"""

ALLOWED = {"notify_oncall", "recheck_image",   # 白名單
           "hold_batch"}
FALLBACK = "notify_oncall"     # 保底：通知值班人員

print("1.", "hold_batch" in ALLOWED)   # 在清單上
print("2.", "stop_line" in ALLOWED)    # 不在清單上
print("3.", "Hold_Batch" in ALLOWED)   # 大小寫不同也不算

reply = {"message": "cam-1 裂紋 0.97",
         "action": "stop_line"}       # 假裝是模型回的
action = reply.get("action")   # 沒有這個鍵 → None
if action not in ALLOWED:      # 不在白名單 → 退回保底
    print("4. 退回", action, "→", FALLBACK)
    action = FALLBACK
print("5. 最後建議（未執行）：", action)
