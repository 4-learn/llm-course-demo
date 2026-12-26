"""這具壞了：corpses/l18b/docker_states.py

只壞一個地方。修好後輸出要和
demo/install-precheck/docker_states.py 一模一樣。

原本用途：把 Docker 檢查結果分成三種，用模擬案例逐一驗收。

這台機器有沒有 Docker 都能跑：案例是模擬的檢查結果。
在 repo 根目錄執行：
    python corpses/l18b/docker_states.py
"""


def docker_state(path, code):
    # path：which 找到的位置（None＝找不到）
    # code：docker info 的 returncode（沒跑就是 None）
    if path == "":
        return "命令不存在"   # 連命令都沒有，不用再問服務
    if code == 0:
        return "可連線"       # 服務有回應
    return "服務不可用"       # 有命令，但服務沒開或沒權限


CASES = [  # (情境, path, code, 預期)：模擬資料
    ("沒裝 Docker", None, None, "命令不存在"),
    ("裝了沒啟動", "/usr/bin/docker", 1, "服務不可用"),
    ("沒有權限", "/usr/bin/docker", 1, "服務不可用"),
    ("一切正常", "/usr/bin/docker", 0, "可連線"),
]
for name, path, code, expected in CASES:
    got = docker_state(path, code)
    mark = "✓" if got == expected else "✗"
    print(f"{mark} {name}：{got}（預期 {expected}）")
