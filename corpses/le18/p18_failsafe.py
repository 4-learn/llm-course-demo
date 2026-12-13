"""選修 E18 workshop（只壞一個地方）：心跳與安全狀態——斷線、逾時、亂指令、單張誤判，都要回到安全。

全部是「模擬」：沒有 ESP32-CAM、沒有真的 VLM。
- FakeESP32：用 Python 模擬韌體的看門狗（真的韌體用 millis() 計時）
- 假 VLM：本機 http.server，/slow 故意睡 3 秒、/fast 馬上回 led_on
講義寫 httpx timeout；這裡用標準函式庫 urllib 的 timeout，概念相同。
只用標準函式庫。在 repo 根目錄執行（約 5 秒）：
    python corpses/le18/p18_failsafe.py
"""

import json
import threading
import time
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

BEAT_S = 0.5          # 電腦多久送一次心跳
WATCHDOG_S = 2.0      # 韌體：超過幾秒沒心跳就關燈（學生只調這些秒數）
VLM_TIMEOUT_S = 1.0   # 問 VLM 最多等幾秒
ALLOWED = {"led_on", "led_off"}   # E17 的白名單
N = 3                 # E16 的去抖動：連續 N 張一樣才動作


class FakeESP32:
    """模擬韌體：LED 狀態＋看門狗。安全狀態寫在這裡，不靠 AI。"""

    def __init__(self):
        self.led = True                  # 一開始燈是亮的
        self.beat = threading.Event()    # 收到心跳就 set()
        self.t0 = time.monotonic()
        self.log = []                    # (毫秒, 事件)

    def millis(self):                    # 模擬韌體的 millis()
        return int((time.monotonic() - self.t0) * 1000)

    def heartbeat(self):                 # 電腦呼叫：我還活著
        self.log.append((self.millis(), "beat"))
        self.beat.set()

    def watchdog(self):                  # 韌體自己的迴圈
        while True:
            if self.beat.wait(timeout=WATCHDOG_S):  # 等到心跳？
                pass                     # 收到了，等下一次
                continue
            self.led = False             # 等不到：自己關燈
            self.log.append((self.millis(), "SAFE"))
            return


def network_down(beats=4):
    """送 beats 次心跳後網路斷了，看 LED 會不會自己關。"""
    esp = FakeESP32()
    dog = threading.Thread(target=esp.watchdog, daemon=True)
    dog.start()
    for _ in range(beats):               # 0.0、0.5、1.0、1.5 秒各一次
        esp.heartbeat()
        time.sleep(BEAT_S)
    # ↑ 之後就不再送心跳＝斷線
    dog.join(timeout=WATCHDOG_S + 1)     # 最多等看門狗反應
    for ms, what in esp.log:
        print(f"    t={ms / 1000:.1f}s {what}")
    return "SAFE" if not esp.led else "ON"


class FakeVLM(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/slow":
            time.sleep(3)                # 故意比 timeout 慢
        body = json.dumps({"action": "led_on"}).encode()
        self.send_response(200)
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):        # 不印存取紀錄
        pass


def ask_vlm(url):
    """問 VLM 要做什麼；逾時或出錯一律回 'unknown'。"""
    try:
        with urllib.request.urlopen(url, timeout=VLM_TIMEOUT_S) as r:
            return json.load(r)["action"]
    except (TimeoutError, OSError, ValueError, KeyError):
        return "unknown"


def decide(replies):
    """安全閘：最近幾張的 VLM 回覆 → SAFE / BLOCK / IGNORE / ACT。"""
    last = replies[-1]
    if last == "unknown":                # 1. 不知道 → 不動作
        return "SAFE"
    if last not in ALLOWED:              # 2. 不在白名單 → 擋
        return "BLOCK"
    recent = replies[-N:]
    if len(recent) < N or any(r != last for r in recent):
        return "IGNORE"                  # 3. 沒連續 N 張 → 忽略
    return "ACT"                         # 4. 都過了才動作


def main():
    server = ThreadingHTTPServer(("127.0.0.1", 0), FakeVLM)
    server.daemon_threads = True
    threading.Thread(target=server.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{server.server_port}"

    print("[network_down] 心跳 4 次後斷線：")
    t0 = time.monotonic()
    got = {"network_down": network_down()}
    print(f"    LED -> {got['network_down']}，"
          f"本段共 {time.monotonic() - t0:.1f} 秒")

    t0 = time.monotonic()
    reply = ask_vlm(base + "/slow")
    print(f"[vlm_timeout] 回覆={reply!r}，等了 {time.monotonic() - t0:.1f} 秒")
    got["vlm_timeout"] = decide([reply])
    got["invalid_action"] = decide(["delete_all"] * 3)
    got["single_frame_fp"] = decide(["led_off", "led_off", "led_on"])

    expect = {"network_down": "SAFE", "vlm_timeout": "SAFE",
              "invalid_action": "BLOCK", "single_frame_fp": "IGNORE"}
    print()
    for name, want in expect.items():
        mark = "PASS" if got[name] == want else "FAIL"
        print(f"{name:<16} -> {got[name]:<6} {mark}")

    normal = [ask_vlm(base + "/fast") for _ in range(N)]
    print(f"\n對照組 normal：{normal} -> {decide(normal)}")


if __name__ == "__main__":
    main()
