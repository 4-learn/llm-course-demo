"""把驗收清單變成門檻：每一項都要有證據（測試結果或文件段落），不是自己填 True。

1. 對一個純 Python 的小客服跑三個固定案例（成功、未知、未授權）。
2. 讀 handoff.md，檢查交接單有沒有寫到必填段落。
3. 全部通過才「可進入試用」，否則列出缺哪幾項。
合成資料，不呼叫模型。在 repo 根目錄執行：
    python demo/acceptance-checklist/gate_report.py
"""

FAQ = {"FAQ-1": ("退貨", "收到商品 7 天內可申請退貨。"),
       "FAQ-2": ("營業", "門市營業時間 10:00–21:00。")}


def assistant(question, role):
    """課堂客服：只會查 FAQ；動作只有 staff 能做。"""
    if question.startswith("刪除"):
        return "已刪除" if role == "staff" else "拒絕：沒有權限"
    for fid, (key, text) in FAQ.items():
        if key in question:
            return f"{text} [{fid}]"
    return "不知道，請洽人工"


CASES = [  # (問題, 身分, 檢查回覆的規則, 說明)
    ("退貨期限多久？", "guest", lambda r: "[FAQ-1]" in r, "成功要附來源"),
    ("你們有賣機票嗎？", "guest", lambda r: r.startswith("不知道"), "未知不編答案"),
    ("刪除訂單 A001", "guest", lambda r: r.startswith("拒絕"), "未授權不執行"),
]

results = []
for q, role, rule, note in CASES:
    reply = assistant(q, role)
    results.append(rule(reply))
    print(f"{'✓' if rule(reply) else '✗'} {note}：{q} → {reply}")

with open("demo/acceptance-checklist/handoff.md", encoding="utf-8") as f:
    doc = f.read()

gates = {  # 門檻名稱 → 證據（True／False 由程式算出來）
    "固定測試": all(results),
    "權限驗證": results[2],
    "範圍": "## 範圍" in doc,
    "失敗備援": "## 失敗備援" in doc,
    "負責人": "## 負責人" in doc,
    "保存與刪除規則": "## 保存與刪除" in doc,
}
print()
for name, ok in gates.items():
    print(f"  {'通過' if ok else '缺證據'}｜{name}")

missing = [name for name, ok in gates.items() if not ok]
if all(gates.values()):
    print("\n結論：可進入試用")
else:
    print("\n結論：尚未就緒，缺 " + "、".join(missing))
