"""工具呼叫：先檢查，再執行。一次測多筆「模型提出的工具請求」。

第一筆的參數文字，是 2026-12-13 nvidia/nemotron-3.5-lightning-30b-a3b
實際回傳的 tool call；其他幾筆是故意做壞的請求。
在 repo 根目錄執行：
    python demo/validated-tool/check_requests.py
"""
import json


def count_letter(text, letter):
    return text.count(letter)


ALLOWED = {"count_letter": count_letter}  # 白名單：只有登記的能跑


def run_request(name, raw_args):
    if name not in ALLOWED:                # 1. 名字要在白名單
        return "拒絕：未知工具"
    args = json.loads(raw_args)            # 2. 文字 → dict
    if set(args) != {"text", "letter"}:    # 3. 欄位剛好這兩個
        return "拒絕：欄位不對"
    if not isinstance(args["text"], str):  # 4. text 要是文字
        return "拒絕：text 不是文字"
    letter = args["letter"]
    if not isinstance(letter, str) or len(letter) != 1:
        return "拒絕：letter 要剛好 1 個字"  # 5. letter 只能 1 字
    return ALLOWED[name](**args)           # 6. 全部通過才執行


# 每一組：(工具名稱, 模型給的參數文字, 應該得到)
cases = [
    ("count_letter", '{"text": "banana", "letter": "a"}', "3"),
    ("count_letter", '{"text": "banana", "letter": "an"}', "拒絕"),
    ("delete_file", '{"path": "notes.txt"}', "拒絕"),
    ("count_letter", '{"text": 123, "letter": "a"}', "拒絕"),
    ("count_letter", '{"text": "hi", "letter": "h", "x": 1}', "拒絕"),
]

if __name__ == "__main__":  # 被別的檔案 import 時不跑測試（照抄就好）
    for name, raw, expected in cases:
        got = run_request(name, raw)
        mark = "✓" if str(got).startswith(expected) else "✗"
        print(f"{mark} {name} {raw}")
        print(f"    → {got}（應該：{expected}）")
