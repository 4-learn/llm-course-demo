"""第 14 講第 4 關：圖書館櫃台的原始留言（raw.jsonl）一行一行體檢。

壞行記下行號和原因，不讓整份停下來；重複的、和考題一樣的都移出。
留下來的，就是 train_lora.py 拿去訓練的 train.jsonl（程式最後會比對）。
最後再確認：練習題、小考題、考題三份之間，沒有一模一樣的題目。
只檢查資料，不訓練、不需要下載模型。在 repo 根目錄執行：
    python demo/finetuning-lora/clean_data.py
"""
import json

DATA = "demo/finetuning-lora/data/"
CODES = {"LIB-A", "LIB-B", "LIB-C"}   # 館內只有這三個代碼


def problem(row):
    """回傳這筆的問題；沒問題回 None。"""
    if not isinstance(row, dict):
        return "不是物件 {...}"
    msgs = row.get("messages")
    if not isinstance(msgs, list) or not msgs:
        return "messages 是空的"
    if msgs[-1].get("role") != "assistant":
        return "缺示範答案（最後一句不是 assistant）"
    if msgs[-1].get("content") not in CODES:
        return f"不是館內代碼：{msgs[-1].get('content')}"
    return None


def question(row):
    return row["messages"][0]["content"]


with open(DATA + "test.jsonl", encoding="utf-8") as f:
    exam = {question(json.loads(line)) for line in f}   # 考題先鎖起來

kept, seen = [], set()
with open(DATA + "raw.jsonl", encoding="utf-8") as f:
    for no, line in enumerate(f, start=1):
        try:
            row = json.loads(line)
        except json.JSONDecodeError:
            print(f"第 {no:>2} 行 ✗ JSON 壞掉，讀不進來")
            continue                                    # 記下來，繼續下一行
        why = problem(row)
        if why:
            print(f"第 {no:>2} 行 ✗ {why}")
            continue
        q = question(row)
        if q in seen:
            print(f"第 {no:>2} 行 – 重複，略過")
            continue
        if q in exam:
            print(f"第 {no:>2} 行 – 和考題一樣，移出訓練")
            continue
        seen.add(q)
        kept.append(row)

print(f"\n原始 {no} 行 → 可訓練 {len(kept)} 筆")
with open(DATA + "train.jsonl", encoding="utf-8") as f:
    train = [json.loads(line) for line in f]
print("和 train.jsonl 一模一樣：", kept == train)

# 最後檢查：練習題（train）、小考題（valid）、考題（test）三份之間不能有重複
three = {}
for name in ["train", "valid", "test"]:
    with open(DATA + name + ".jsonl", encoding="utf-8") as f:
        three[name] = {question(json.loads(line)) for line in f}
print("練習題和小考題重複：", len(three["train"] & three["valid"]), "題")
print("練習題和考題重複：", len(three["train"] & three["test"]), "題")
print("小考題和考題重複：", len(three["valid"] & three["test"]), "題")
