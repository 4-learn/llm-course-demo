"""工具選擇評估矩陣：同一組條件，依任務決定誰「合格／不合格／待實測」。

不比品牌，只看這個任務的必要條件（門檻）有沒有證據：
  - 固定案例：demo/tool-matrix/run_cases.py 量出的通過題數（None = 還沒實測）
  - 資料留在本機：工具的部署方式決定
還沒實測的格子是 None，程式一律標「待實測」，不當成通過、也不當成失敗。
不呼叫模型。在 repo 根目錄執行：
    python demo/tool-matrix/tool_matrix.py
"""

TOOLS = {  # 候選工具 → 量到的證據（None = 還沒實測）
    "雲端 API": {"固定案例": 2, "不出本機": False},  # run_cases.py cloud，2026-12-14 Mac 重跑
    "地端模型": {"固定案例": 2, "不出本機": True},  # run_cases.py local，qwen3:4b-instruct，2026-12-14 Mac 實測
    "規則程式": {"固定案例": 3, "不出本機": True},   # gate_report.py 的小客服，不用模型
}

TASKS = {  # 任務 → 必要條件（每條是一個 lambda：給證據，回 True/False）
    "A 公開 FAQ": {
        "固定案例 3/3": lambda t: t["固定案例"] >= 3,
    },
    "B 含顧客個資": {
        "固定案例 3/3": lambda t: t["固定案例"] >= 3,
        "資料不出本機": lambda t: t["不出本機"],
    },
}


def judge(evidence, rules):
    """全部條件都過才合格；有證據是 None 的，先標待實測。"""
    if None in evidence.values():        # 先擋還沒實測的，不拿去比
        return "待實測", "缺 " + "、".join(
            k for k, v in evidence.items() if v is None)
    failed = [n for n, r in rules.items() if not r(evidence)]
    if all(r(evidence) for r in rules.values()):
        return "合格", ""                 # 全部條件都過
    return "不合格", "、".join(failed)

for task, rules in TASKS.items():
    print(f"任務 {task}（條件：{'、'.join(rules)}）")
    for tool, evidence in TOOLS.items():
        result, why = judge(evidence, rules)
        print(f"  {tool}｜{result}" + (f"｜{why}" if why else ""))
    print()
