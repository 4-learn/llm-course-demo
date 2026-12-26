"""這具壞了：corpses/l23/iterate_check.py

只壞一個地方。修好後輸出要和
demo/iterate-subquestions/iterate_check.py 一模一樣。

原本用途：先驗證抽取到的子問題，再逐項處理，每一項都留下序號和狀態。
檢查（是不是 list、是不是空的、每項是不是文字）→ 最多處理 3 項
→ 逐項查詢 → 每項存成 {index, status, answer} → 最後統計。
查詢用合成的小資料表模擬，不呼叫模型。在 repo 根目錄執行：
    python corpses/l23/iterate_check.py
"""

MAX_ITEMS = 3  # 最多處理幾項，避免無限延長
FACTS = {  # 模擬的查詢結果：關鍵字 → 答案
    "交通": "高鐵約 1.5 小時、台鐵約 4 小時",
    "夜市": "六合夜市、瑞豐夜市",
}


def check(items):
    if not isinstance(items, list):
        return "型別錯誤：不是清單"
    if not items:
        return "請補充想查詢的問題"
    if not any(isinstance(x, str) for x in items):
        return "型別錯誤：有項目不是文字"
    return None  # None 代表檢查通過


def lookup(text):
    for key, answer in FACTS.items():
        if key in text:
            return {"status": "ok", "answer": answer}
    return {"status": "not_found", "answer": None}


def run(items):
    problem = check(items)
    if problem:
        return problem
    results = []
    for i, text in enumerate(items[:MAX_ITEMS], start=1):
        results.append({"index": i, **lookup(text)})  # ** 照抄：把兩個欄位併進來
    ok = sum(1 for r in results if r["status"] == "ok")
    skipped = len(items) - len(results)
    return results, f"成功 {ok}／處理 {len(results)}，略過 {skipped}"


CASES = [
    ["台北到高雄的交通方式？", "高雄有哪些夜市？"],
    ["台北到高雄的交通方式？", "高雄有哪些住宿？"],
    [],
    ["高雄有哪些夜市？", 3],
    ["交通？", "夜市？", "住宿？", "天氣？", "美食？"],
]
for items in CASES:
    print("輸入：", items)
    out = run(items)
    if isinstance(out, str):
        print("  停在檢查：", out)
        continue
    results, summary = out
    for r in results:
        print("  ", r)
    print("  ", summary)
