"""選修 E14：本機「假服務」——模擬雲端逾時、忙線、斷線（【模擬】，不是模型）。

每個假服務都是本機的 http.server，只會回一句固定的字，假裝自己是
OpenAI 相容的 /v1/chat/completions。用來練 timeout、重試、fallback 的程式邏輯，
不能拿來當模型的回覆或延遲數字。
被 simulate.py、corpses/le14/simulate.py import 使用；只用標準函式庫。
模式：
    ok    馬上回固定的字
    slow  先睡 slow_s 秒才回（比 timeout 久 → 逾時）
    flaky 第 1 次回 503（忙線），之後正常
    down  沒有人在聽的埠號（連不上）
"""

import json
import socket
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer


def _reply(text):
    """OpenAI 相容格式的最小回覆（照抄就好）。"""
    return {"id": "fake", "object": "chat.completion", "created": 0,
            "model": "fake",
            "choices": [{"index": 0, "finish_reason": "stop",
                         "message": {"role": "assistant", "content": text}}],
            "usage": {"prompt_tokens": 0, "completion_tokens": 0,
                      "total_tokens": 0}}


def start(mode, text="（假服務固定回覆）", slow_s=3.0):
    """開一個假服務，回傳它的 base_url。"""
    if mode == "down":                       # 借一個空埠號，馬上放掉
        s = socket.socket()
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]
        s.close()
        return f"http://127.0.0.1:{port}/v1"
    calls = {"n": 0}

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):        # 不要印存取紀錄
            pass

        def do_POST(self):
            self.rfile.read(int(self.headers.get("Content-Length", 0)))
            calls["n"] += 1
            if mode == "slow":
                time.sleep(slow_s)           # 故意拖時間
            if mode == "flaky" and calls["n"] == 1:
                code, body = 503, {"error": {"message": "busy (fake)"}}
            else:
                code, body = 200, _reply(text)
            data = json.dumps(body, ensure_ascii=False).encode()
            try:
                self.send_response(code)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(data)))
                self.end_headers()
                self.wfile.write(data)
            except (BrokenPipeError, ConnectionResetError):
                pass                         # 對方早就不等了

    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    server.daemon_threads = True
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return f"http://127.0.0.1:{server.server_port}/v1"
