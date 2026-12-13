"""corpses/le14：共用服務的限流（模擬）——這具壞了，只壞一個地方。

症狀：「每人限 1」和「沒限流」的數字一模一樣，限流好像沒作用。
修好後，輸出要和 python demo/shared-limit/load_test.py 逐字相同。
（用的是 demo/shared-limit/mock_m4.py 模擬的 M4，每張 100 ms、一次 1 張）
在 repo 根目錄執行：
    python corpses/le14/load_test.py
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
            sem = asyncio.Semaphore(limit)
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
