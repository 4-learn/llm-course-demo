"""basics/b18b_which_and_run.py：最小範例。

新工具：shutil.which（找命令在哪）
        subprocess.run（替你跑一個命令）
在 repo 根目錄執行：
    python basics/b18b_which_and_run.py
"""

import shutil
import subprocess

# 1. which：在 PATH 裡找命令；找到回傳路徑，找不到回傳 None
print("1.", shutil.which("python3"))
print("2.", shutil.which("docker"))

# 2. run：替你打一個命令；list 裡一格放一個字
r = subprocess.run(["git", "--version"],
                   capture_output=True,  # 把輸出收回來
                   text=True)            # 收成文字
print("3.", r.returncode)      # 0＝成功，其他＝失敗
print("4.", r.stdout.strip())  # 命令印出的文字
