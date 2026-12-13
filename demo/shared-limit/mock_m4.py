"""選修 E14：「模擬」的共用 M4 服務（給 load_test.py import，不用直接執行）。

上課時全班打同一台 M4；這台教學機沒有 M4，所以用 asyncio 假裝一台：
  - 一次只處理 1 張（M4 = asyncio.Semaphore(1)），排隊先來先做
  - 每張固定花 100 ms（SERVICE_MS），全部是「模擬」數字
  - 用「預定完成時間」來睡，誤差不會一張一張累積，輸出才穩定
    （假設大家在同一瞬間送出；中間有空檔的情況這裡不處理）
照抄就好：學生只需要知道 await ask_m4(...) 會「排隊 → 處理 → 回來」。
"""

import asyncio

SERVICE_MS = 100                 # 模擬：每張圖 M4 要算 100 ms

_m4 = None                       # M4 本身：一次只能做 1 張
_free_at = 0.0                   # M4 下一次有空的時間（秒）


def reset():
    """每次重新測之前呼叫：清空 M4 的排隊狀態。"""
    global _m4, _free_at
    _m4 = asyncio.Semaphore(1)
    _free_at = 0.0


async def ask_m4(who, image):
    """送一張圖給（模擬的）M4，回傳 M4 的回覆字串。"""
    global _free_at
    loop = asyncio.get_running_loop()
    async with _m4:                              # 排隊：輪到才進來
        start = _free_at or loop.time()  # 模擬：大家同時送，直接接上一張
        _free_at = start + SERVICE_MS / 1000      # 這張預定做完的時間
        await asyncio.sleep(_free_at - loop.time())  # 模擬推論
    return f"{who}/{image}: ok"
