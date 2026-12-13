"""這具壞了：corpses/l23/nodes.py

只壞一個地方。修好後輸出要和
demo/split-workflow-steps/nodes.py 一模一樣。

原本用途：流程拆成節點 normalize（清理）→ classify（分類）→ 各出口；
聊天和批次兩種入口共用同一套節點。只有空白的輸入要回「請輸入問題」，
不能送進一般問答。在 repo 根目錄執行：
    python corpses/l23/nodes.py
"""
# 規則表：(關鍵字, 出口)，越前面越優先
RULES = [("退貨", "退貨流程"), ("配送", "配送查詢")]


def normalize(text):  # 節點 1：清理空白，回傳字串
    return " ".join(text.split(" "))


def classify(clean):  # 節點 2：只收清理過的字串，回傳出口名稱
    if not clean:
        return "請輸入問題"  # 空的不往下送
    for keyword, exit_name in RULES:
        if keyword in clean:
            return exit_name
    return "一般問答流程"


def chat(message):  # 入口 A：聊天，一次一句，回一句
    return classify(normalize(message))


def batch(messages):  # 入口 B：批次，一次一批，回統計
    counts = {}
    for m in messages:
        exit_name = classify(normalize(m))
        counts[exit_name] = counts.get(exit_name, 0) + 1
    return counts


INPUTS = ["  想辦理退貨  ", "配送到哪了？", "你好", "   ", "　\t"]
for m in INPUTS:
    print("聊天", repr(m), "→", chat(m))
print("批次", batch(INPUTS))
