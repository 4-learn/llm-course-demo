"""假的 ESP32-CAM：在自己電腦上開一個小網站，GET /capture 回一張 JPEG。

沒有真的相機和 Wi-Fi：回傳的是 frame.jpg（合成圖），
並故意「拖一下」再回，模擬 Wi-Fi 傳輸的時間（模擬）。
拖多久用固定亂數種子決定，第 13 張故意卡一下（模擬 Wi-Fi 不穩）。
給 capture_latency.py 用 import 叫起來，不用單獨執行。
"""

import random
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

with open("demo/capture-latency/frame.jpg", "rb") as f:
    JPEG = f.read()                       # 每次都回同一張圖

rng = random.Random(12)                   # 固定種子：每次拖的時間序列一樣
DELAYS_MS = [rng.randint(90, 170) for _ in range(20)]
DELAYS_MS[12] = 650                       # 第 13 張：Wi-Fi 卡住（模擬）
count = 0


class CamHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        global count
        if self.path != "/capture":
            self.send_response(404)
            self.end_headers()
            return
        time.sleep(DELAYS_MS[count % 20] / 1000)  # 模擬拍照＋Wi-Fi 傳輸
        count += 1
        self.send_response(200)
        self.send_header("Content-Type", "image/jpeg")
        self.send_header("Content-Length", str(len(JPEG)))
        self.end_headers()
        self.wfile.write(JPEG)

    def log_message(self, *args):  # 不印每次請求的紀錄
        pass


def start():
    """在背景開假相機，回傳網址開頭，例如 http://127.0.0.1:54321"""
    server = ThreadingHTTPServer(("127.0.0.1", 0), CamHandler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return f"http://127.0.0.1:{server.server_port}"
