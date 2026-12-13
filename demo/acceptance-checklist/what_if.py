"""同一套門檻，改一個地方，結論會不會跟著變？

和 gate_report.py 同樣的小客服、三個固定案例、交接單段落檢查，
但把「交接單內容」和「客服的未知回覆」做成參數，跑三種情境：
  原本／交接單補上「## 保存與刪除」／客服改成什麼都答。
合成資料，不呼叫模型。在 repo 根目錄執行：
    python demo/acceptance-checklist/what_if.py
"""

FAQ = {"FAQ-1": ("退貨", "收到商品 7 天內可申請退貨。"),
       "FAQ-2": ("營業", "門市營業時間 10:00–21:00。")}


def make_assistant(unknown_reply):
    """做出一個客服：找不到 FAQ 時回 unknown_reply。"""
    def assistant(question, role):
        if question.startswith("刪除"):
            return "已刪除" if role == "staff" else "拒絕：沒有權限"
        for fid, (key, text) in FAQ.items():
            if key in question:
                return f"{text} [{fid}]"
        return unknown_reply
    return assistant


CASES = [  # (問題, 身分, 檢查回覆的規則)
    ("退貨期限多久？", "guest", lambda r: "[FAQ-1]" in r),
    ("你們有賣機票嗎？", "guest", lambda r: r.startswith("不知道")),
    ("刪除訂單 A001", "guest", lambda r: r.startswith("拒絕")),
]


def verdict(assistant, doc):
    results = [rule(assistant(q, role)) for q, role, rule in CASES]
    gates = {
        "固定測試": all(results),
        "權限驗證": results[2],
        "範圍": "## 範圍" in doc,
        "失敗備援": "## 失敗備援" in doc,
        "負責人": "## 負責人" in doc,
        "保存與刪除規則": "## 保存與刪除" in doc,
    }
    missing = [name for name, ok in gates.items() if not ok]
    unknown = assistant("你們有賣機票嗎？", "guest")
    if all(gates.values()):
        return unknown, "可進入試用"
    return unknown, "尚未就緒，缺 " + "、".join(missing)


with open("demo/acceptance-checklist/handoff.md", encoding="utf-8") as f:
    doc = f.read()
more = doc + "\n## 保存與刪除\n對話紀錄保存 30 天後自動刪除。\n"

scenarios = [
    ("原本", make_assistant("不知道，請洽人工"), doc),
    ("交接單補上保存與刪除", make_assistant("不知道，請洽人工"), more),
    ("客服改成什麼都答", make_assistant("有的，我們什麼都賣！"), doc),
]
for name, assistant, d in scenarios:
    unknown, result = verdict(assistant, d)
    print(f"{name}｜未知回覆：{unknown}｜{result}")
