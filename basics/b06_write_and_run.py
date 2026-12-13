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
    r = subprocess.run([sys.executable, "hello.py"],
                       cwd=lab, capture_output=True,
                       text=True)  # 把輸出收成文字
    print("2. 結束碼：", r.returncode)  # 0＝正常結束
    print("3. 輸出：", r.stdout.strip())
