"""一次檢查多個模型服務端點：會送到本機，還是送出這台電腦？

只解析設定字串，不會連線、不會掃描。在 repo 根目錄執行：
    python demo/local-endpoint-check/check_many.py
"""

from urllib.parse import urlparse

LOCAL = {"127.0.0.1", "localhost", "::1"}  # loopback：只連回自己這台


def is_local(url):
    host = urlparse(url).hostname  # 拆出主機（不含連接埠）
    return host in LOCAL           # 在名單裡才算本機


endpoints = [
    "http://127.0.0.1:11434",
    "http://localhost:11434",
    "http://[::1]:11434",              # IPv6 要加中括號
    "http://192.168.1.20:11434",       # 區網的另一台
    "http://example.com:11434",        # 外部網域
    "http://127.0.0.1.example.com",    # 長得像，其實是外部
]

for url in endpoints:
    where = "本機" if is_local(url) else "外部"
    print(where, url)
