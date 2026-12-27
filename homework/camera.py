"""第 2 份綜合作業：用一句話叫 ESP32 拍照（第 16～22 講）

一句話進來 → 判斷是不是要拍照、要大張還是小張 → 呼叫 ESP32 的 /capture → 存檔 → 回一句話
Langflow 版：這個檔案的 take_photo() 會貼進自訂元件，當 Agent 的「拍照」工具（第 18、19 講）

你要補 4 個 TODO。對答案（repo 根目錄）：
    python homework/check.py
.env 要有（見 .env.example 的 ESP32 段）：
    ESP32_URL=http://127.0.0.1:8032      假 ESP32；真板子換成它的網址（或 tunnel 網址）
    ESP32_KEY=esp32-demo-key
"""
import os
import time

import requests
from dotenv import load_dotenv

load_dotenv(".env")
URL = os.environ.get("ESP32_URL", "http://127.0.0.1:8032")
KEY = os.environ.get("ESP32_KEY", "")
SIZES = ["small", "large"]        # 白名單：只有這兩種
SAVE_DIR = "photos"


# ── 任務 1：聽懂要不要拍照（第 16、22 講）─────────────
def want_photo(text):
    # TODO 任務 1：判斷這句話是不是要拍照，回傳 True／False
    #   拍照的說法：拍、照片、看一下、畫面（任一個出現就算）
    #   例：「幫我拍一張」→ True；「現在幾點」→ False
    #   提示：any(…)（第 22 講）
    return False


def pick_size(text):
    # TODO 任務 1（續）：有「大」「清楚」「高畫質」任一個 → "large"，否則 "small"
    return "small"


# ── 任務 2：只收白名單參數（第 19 講）────────────────
def check_size(size):
    # TODO 任務 2：size 不是字串，或不在 SIZES 裡 → 回 (422, "size 只能是 small 或 large")
    #   合法 → 回 (200, size)
    #   為什麼：模型可能給 "huge"、"1080p"、甚至一段指令；不能直接丟給板子
    return 500, "TODO"


# ── 任務 3：呼叫 ESP32 拍照、存檔（第 4、19 講）──────────
def take_photo(size="small"):
    # TODO 任務 3：拍一張照存到 photos/，回一句話（字串）
    #   1. code, size = check_size(size)；code 不是 200 → 回 "拍照失敗：" + size
    #   2. requests.get(URL + "/capture", params={"size": size},
    #                   headers={"X-API-Key": KEY}, timeout=10)
    #   3. 狀態碼不是 200 → 回 "拍照失敗：HTTP " + 狀態碼
    #   4. 存成 photos/photo-時間.jpg（時間用 str(int(time.time() * 1000))，同一秒拍兩張才不會蓋掉）（os.makedirs(SAVE_DIR, exist_ok=True)；r.content 是照片）
    #   5. 回 "拍好了：" + 檔名 + "（" + 大小 + " bytes）"
    #   連不上（requests.exceptions.RequestException）→ 回 "拍照失敗：連不上 ESP32"
    return "TODO"


# ── 任務 4：一句話 → 回覆（第 16、17、22 講）──────────
def handle(text):
    # TODO 任務 4：
    #   清理後是空的            → "請輸入指令"
    #   want_photo 是 False     → "這個我還不會，請說「幫我拍一張」"
    #   否則                    → take_photo(pick_size(text)) 的結果
    return "TODO"


if __name__ == "__main__":
    for q in ["幫我拍一張", "拍一張清楚的", "現在幾點？", "   "]:
        print(repr(q), "→", handle(q))
