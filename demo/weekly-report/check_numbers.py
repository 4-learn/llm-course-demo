"""選修 E13：檢查模型寫的建議，裡面的數字是不是都來自 stats.json（不能編數字）。

做法：把建議裡所有數字挑出來，一個一個查「統計表裡有沒有這個數」。
有一個查不到就標 ✗，這份建議退回，不能直接交給主管。
只用標準函式庫，不連網。在 repo 根目錄執行：
    python demo/weekly-report/check_numbers.py                  # 手寫範例 reply_sample.txt
    python demo/weekly-report/check_numbers.py reply_stats.txt  # ask_cloud.py 跑完的回覆
"""

import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).parent
NUM = r"\d+(?:\.\d+)?"                    # 一串數字，可帶小數點
BULLET = r"^\s*(?:\d+[.)、](?!\d)|[-*•])\s*"  # 行首「1.」「-」是條列（0.98 不算）


def numbers_in(text):
    """挑出文字裡所有數字（行首條列編號不算），"06" 和 "6" 算同一個數。"""
    nums = []
    for line in text.splitlines():
        line = re.sub(BULLET, "", line)   # 先拿掉「1.」「-」
        nums += [float(n) for n in re.findall(NUM, line)]
    return nums


def check(reply, stats):
    allowed = set(numbers_in(json.dumps(stats, ensure_ascii=False)))
    bad = []
    for line in reply.splitlines():
        for n in numbers_in(line):
            if n not in allowed:          # 統計表裡沒有這個數
                bad.append((n, line.strip()))
    return bad


if __name__ == "__main__":
    name = sys.argv[1] if len(sys.argv) > 1 else "reply_sample.txt"
    stats = json.loads((HERE / "stats.json").read_text(encoding="utf-8"))
    reply = (HERE / name).read_text(encoding="utf-8")
    found = numbers_in(reply)
    bad = check(reply, stats)
    print(f"{name}：建議裡有 {len(found)} 個數字")
    for n, line in bad:
        print(f"  ✗ {n:g} 不在統計裡：{line[:36]}")
    if bad:
        print(f"結果：{len(bad)} 個數字查不到 → 退回，不能交出去")
    else:
        print("結果：每個數字都查得到 ✓ 可以交給主管")
