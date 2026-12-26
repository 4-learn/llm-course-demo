"""這具壞了：corpses/l24/validate_render.py

只壞一個地方。修好後輸出要和
demo/template-transform/validate_render.py 一模一樣。

原本用途：資料物件先驗證，通過了才套模板；沒通過就回錯誤狀態，不套模板。
模板只負責「呈現」：不補資料、不猜型別。原物件的 amount 保持數字，
後面的節點要比大小、加總，用的是物件，不是顯示用的句子。
資料全是合成的。在 repo 根目錄執行：
    python corpses/l24/validate_render.py
"""
import html

ALLOWED = ["待確認", "已付款", "已取消"]  # status 只能是這幾個


def validate(r):
    for key in ["name", "status", "amount"]:
        if key not in r:
            return f"缺少欄位 {key}"
    if not isinstance(r["name"], str) or not r["name"].strip():
        return "name 要是非空文字"
    if r["status"] not in ALLOWED:
        return f"status 不在允許值：{r['status']!r}"
    if not isinstance(r["amount"], int) or r["amount"] < 0:  # True 也擋
        return f"amount 要是非負整數：{r['amount']!r}"
    return None  # 通過


def render(r):
    name = html.escape(r["name"])  # 要放進網頁，先逸出
    return f"{name}：{r['status']}，金額 {r['amount']} 元"


RECORDS = [
    {"name": "林同學", "status": "待確認", "amount": 180},
    {"name": "林同學", "status": "待確認", "amount": "180"},
    {"name": "林同學", "status": "待確認", "amount": True},
    {"name": "林同學", "amount": 180},
    {"name": "<b>王同學</b>", "status": "已付款", "amount": 0},
]
for r in RECORDS:
    problem = validate(r)
    if problem:
        print("✗ 不套模板：", problem)
    else:
        print("✓", render(r))
total = sum(r["amount"] for r in RECORDS if validate(r) is None)
print("通過的金額加總（用物件算）：", total)
