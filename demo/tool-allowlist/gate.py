"""工具閘門：模型提議的工具，程式逐項檢查，通過才執行。

和 demo.py 的差別：除了工具名稱，還檢查參數（欄位、型別、長度）。
summarize_text 是「測試替身」：不呼叫任何服務，只記錄被執行了幾次。
在 repo 根目錄執行：
    python demo/tool-allowlist/gate.py
"""

CALLS = []                                 # 真的進入工具的紀錄


def summarize_text(text):                  # 測試替身：假裝摘要
    CALLS.append(text)
    return "摘要：" + text[:10]


TOOLS = {"summarize_text": summarize_text}  # 白名單：預設拒絕


def check(name, args):
    if name not in TOOLS:
        return "拒絕：未核准工具"
    if not isinstance(args, dict):
        return "拒絕：參數不是 dict"
    if set(args) != {"text"}:               # 欄位剛好只有 text
        return "拒絕：欄位不對"
    if not isinstance(args["text"], str):
        return "拒絕：text 不是字串"
    if not 0 < len(args["text"].strip()) <= 2000:
        return "拒絕：text 長度不對"
    return "通過"


def run(name, args):
    verdict = check(name, args)
    if verdict != "通過":
        return verdict                      # 拒絕：不執行
    return TOOLS[name](**args)              # 全部通過才執行


CASES = [
    ("summarize_text", {"text": "公開說明"}),
    ("send_email", {"to": "x@example.com"}),
    ("summarize_text", {"text": 42}),
    ("summarize_text", {"text": "字" * 2001}),
    ("summarize_text", {"text": "公開說明", "to": "x@example.com"}),
    ("summarize_text", ["公開說明"]),
]

if __name__ == "__main__":
    for name, args in CASES:
        shown = str(args)
        if len(shown) > 30:                 # 太長的只印前 30 字
            shown = shown[:30] + "…"
        print(f"{name} {shown} → {run(name, args)}")
    print("真正進入工具的次數：", len(CALLS))
