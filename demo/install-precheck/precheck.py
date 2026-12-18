"""安裝前檢查（Docker 類工具）：只看、不安裝、不啟動任何服務。

Docker 分三種結果：命令不存在／服務不可用／可連線。
另列 CPU 與記憶體，對照官方文件寫的最低需求。
在 repo 根目錄執行（Linux / macOS）：
    python demo/install-precheck/precheck.py
"""

import os
import shutil
import subprocess

GIB = 1024 ** 3  # 1 GiB 有多少 byte


def docker_state():
    if shutil.which("docker") is None:    # 命令在不在
        return "命令不存在"
    r = subprocess.run(["docker", "info"],  # 服務有沒有回應
                       capture_output=True, text=True)
    return "可連線" if r.returncode == 0 else "服務不可用"


for name in ("docker", "git", "python3"):
    found = shutil.which(name) is not None
    word = "available" if found else "not found"
    print(f"{name}: {word}")
print("Docker 服務：", docker_state())
cpu = os.cpu_count()                      # CPU 核心數
page = os.sysconf("SC_PAGE_SIZE")         # 照抄就好：
ram = page * os.sysconf("SC_PHYS_PAGES") / GIB  # 總記憶體
print(f"CPU {cpu} 核（至少 2）", "✓" if cpu >= 2 else "✗")
ok = "✓" if ram >= 4 else "✗"
print(f"記憶體 {ram:.1f} GiB（至少 4）", ok)
