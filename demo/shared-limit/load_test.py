"""選修 E14：共用服務的限流（模擬）。

情境：全班共用一台 M4（這裡用 mock_m4.py 模擬，每張 100 ms、一次 1 張）。
  - 小明寫迴圈狂送 25 張；另外 5 位同學各送 1 張，大家同時按下送出
  - 比較「沒限流」和「每人最多排 LIMIT 個請求」，其他人要等多久
等待時間＝按下送出 → 拿到回覆。數字全部是模擬，不是 M4 實測。
在 repo 根目錄執行：
    python demo/shared-limit/load_test.py
"""

import asyncio
import statistics
import sys

sys.path.insert(0, "demo/shared-limit")
import mock_m4                                   # noqa: E402

JOBS = [("小明", 25)] + [(f"同學{i}", 1) for i in range(1, 6)]


async def run(limit):
    mock_m4.reset()                              # 每次重測都從空的 M4 開始
    loop = asyncio.get_running_loop()
    t0 = loop.time()
    limits = {}                                  # 每人一個 Semaphore

    async def send(who, n):
        if limit is None:                        # 沒限流：直接排 M4
            await mock_m4.ask_m4(who, n)
        else:
            sem = limits.setdefault(who, asyncio.Semaphore(limit))
            async with sem:                      # 先過自己的關卡
                await mock_m4.ask_m4(who, n)
        return who, round((loop.time() - t0) * 100) * 10  # 幾 ms（取到 10 ms）

    tasks = [send(who, n) for who, count in JOBS for n in range(count)]
    return await asyncio.gather(*tasks)          # 全部同時送出


def report(name, results):
    others = [ms for who, ms in results if who != "小明"]
    hog = [ms for who, ms in results if who == "小明"]
    print(f"{name} 其他 5 位等待中位數 {statistics.median(others):5.0f} ms"
          f" | 狂送的學生 {max(hog):5.0f} ms")


if __name__ == "__main__":
    report("沒限流  ", asyncio.run(run(None)))
    report("每人限 1", asyncio.run(run(1)))
