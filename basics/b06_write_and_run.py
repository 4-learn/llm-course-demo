"""basics/b06_write_and_run.py：最小範例。

新工具：pathlib.Path（寫檔）和 subprocess.run（叫另一支程式）
harness 的「手」就是這兩個動作。在 repo 根目錄執行：
    python basics/b06_write_and_run.py
"""

import subprocess
import sys
import tempfile
from pathlib import Path

# 開一個用完就刪的暫存資料夾（照抄就好）
with tempfile.TemporaryDirectory() as tmp:
    lab = Path(tmp)            # 把路徑包成 Path 物件
    hello = lab / "hello.py"   # 用 / 接資料夾和檔名
    # 1. 寫檔：把一行程式存成 hello.py
    hello.write_text('print("Hello, LLM")\n')
    print("1. 資料夾裡：", [f.name for f in lab.iterdir()])

    # 2. 執行：在 lab 裡跑 python hello.py
    r = subprocess.run(
        [sys.executable, "hello.py"],  # 要執行的指令，一段一個元素
                                       # sys.executable＝正在跑這支程式的 python
        cwd=lab,                # 在 lab 資料夾裡執行；少了它會找不到 hello.py
        capture_output=True,    # 把輸出收進 r.stdout；少了它直接印在畫面，r.stdout 是 None
        text=True,              # 收成文字；少了它會是 b'Hello, LLM\n' 這種位元組
    )
    print("2. 結束碼：", r.returncode)  # 0＝正常結束；不是 0 就是出錯
    print("3. 輸出：", r.stdout.strip())  # .strip() 去掉最後的換行
