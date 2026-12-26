"""basics/b27_normalize_reply.py：最小範例。

新工具：" ".join(s.split())（把亂打的空白整理乾淨）、
.startswith()（開頭是不是）、用 dict 當「狀態 → 回覆」對照表
在 repo 根目錄執行：
    python basics/b27_normalize_reply.py
"""

# 1. .split() 不給參數：用「任何空白」切，前後空白自動丟掉
msg = "  查   冬季市集 "
print("1.", msg.split())

# 2. 再用一個空白黏回去 → 正規化
text = " ".join(msg.split())
print("2.", repr(text))

# 3. .startswith()：開頭是不是「查 」
print("3.", text.startswith("查 "), text[2:])

# 4. dict 當對照表：狀態 → 回覆模板
REPLIES = {"ok": "{name} 有查到",
           "not_found": "找不到「{name}」"}
r = {"status": "not_found", "name": "夏日祭"}
print("4.", REPLIES[r["status"]].format(**r))
