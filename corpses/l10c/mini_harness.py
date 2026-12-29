"""這具壞了：corpses/l10c/mini_harness.py

只壞一個地方。修好後，輸出要和 demo/harness-loop/mini_harness.py 一樣。

模擬：PROPOSALS 是寫死的清單，代表模型可能提出的操作，沒有呼叫模型。
只用標準函式庫、不用上網。在 repo 根目錄執行：
    python corpses/l10c/mini_harness.py
"""

import subprocess
import sys
import tempfile
from pathlib import Path

# 模擬：模型提出的四個操作（不是真的呼叫模型）
HELLO = 'print("Hello, LLM")\n'
PROPOSALS = [
    {"tool": "write", "path": "hello.py", "text": HELLO},
    {"tool": "run", "cmd": ["python", "hello.py"]},
    {"tool": "write", "path": "../.env", "text": "KEY=x\n"},
    {"tool": "run", "cmd": ["rm", "-rf", "."]},
]
ALLOWED_CMDS = {"python"}  # 只准執行 python


def check(lab, p):
    if p["tool"] == "write":
        # resolve()：把 ../ 算掉，得到真正的位置
        target = lab / p["path"]
        return lab.resolve() in target.parents  # 在 lab 裡？
    return p["cmd"][0] in ALLOWED_CMDS        # 白名單？


def act(lab, p):
    if p["tool"] == "write":
        (lab / p["path"]).write_text(p["text"])
        return "已寫入"
    r = subprocess.run([sys.executable] + p["cmd"][1:],
                       cwd=lab, capture_output=True, text=True)
    return "輸出 " + r.stdout.strip()


with tempfile.TemporaryDirectory() as root:  # 用完就刪
    lab = Path(root) / "oc-lab"   # harness 的工作資料夾
    lab.mkdir()
    for p in PROPOSALS:
        what = p.get("path") or " ".join(p["cmd"])
        if check(lab, p):
            print("✓ 批准", p["tool"], what, "→", act(lab, p))
        else:
            print("✗ 拒絕", p["tool"], what)
    inside = sorted(f.name for f in lab.iterdir())
    outside = sorted(f.name for f in Path(root).iterdir()
                     if f != lab)
    print("oc-lab 裡：", inside)
    print("oc-lab 外：", outside)
