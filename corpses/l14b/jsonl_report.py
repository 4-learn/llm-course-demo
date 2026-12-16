"""這具壞了：corpses/l14b/jsonl_report.py

只壞一個地方。修好後輸出要和
demo/finetuning-data-check/jsonl_report.py 一模一樣。

原本用途：微調前逐行檢查 JSONL；壞行要回報行號、繼續檢查下一行，
並去重、把和評估集重複的題目移出訓練。合成資料，不訓練。
在 repo 根目錄執行：
    python corpses/l14b/jsonl_report.py
"""

import json

FOLDER = "demo/finetuning-data-check/"


def problem(row):
    """回傳這筆的問題；沒問題回 None。"""
    if not isinstance(row, dict):
        return "不是物件 {...}"
    msgs = row.get("messages")
    if not isinstance(msgs, list) or not msgs:
        return "messages 不是 list 或是空的"
    for m in msgs:
        if not isinstance(m, dict) or not isinstance(m.get("content"), str):
            return "content 不是字串"
    if msgs[-1].get("role") != "assistant":
        return "最後一句不是 assistant（缺示範答案）"
    return None


def user_text(row):
    return row["messages"][0]["content"]


eval_qs = set()
with open(FOLDER + "eval.jsonl", encoding="utf-8") as f:
    for line in f:
        eval_qs.add(user_text(json.loads(line)))

kept, seen, bad = [], set(), 0
with open(FOLDER + "tickets.jsonl", encoding="utf-8") as f:
    for no, line in enumerate(f, start=1):
        try:
            row = json.loads(line)
        except json.JSONDecodeError as e:
            print(f"第 {no:>2} 行 ✗ 無法解析：{e.msg}")
            bad += 1
            break                        # 記下來，繼續下一行
        why = problem(row)
        if why:
            print(f"第 {no:>2} 行 ✗ {why}")
            bad += 1
            continue
        q = user_text(row)
        if q in seen:
            print(f"第 {no:>2} 行 – 重複，略過：{q}")
            continue
        if q in eval_qs:
            print(f"第 {no:>2} 行 – 和評估集重複，移出訓練：{q}")
            continue
        seen.add(q)
        kept.append(row)
        print(f"第 {no:>2} 行 ✓ {q} → {row['messages'][-1]['content']}")

print(f"\n格式錯誤 {bad} 行；可訓練 {len(kept)} 筆；評估集 {len(eval_qs)} 題（鎖定）")
