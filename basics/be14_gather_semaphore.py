"""選修 E14 最小範例：asyncio.gather、asyncio.Semaphore、dict 存每人一個。

1. async def ＋ await：「等的時候讓別人先做」
2. asyncio.gather：同時送出 3 件事，一起等結果；通行證 3 張 → 約 0.1 秒
3. 3 件共用 Semaphore(1)：一次只放 1 個進去 → 排隊做，約 0.3 秒
4. dict.setdefault：每人第一次出現才建一個 Semaphore，之後拿同一個
只用標準函式庫。在 repo 根目錄執行：
    python basics/be14_gather_semaphore.py
"""

import asyncio, time

async def job(name, sem):
    async with sem:                     # 拿到通行證才進來
        await asyncio.sleep(0.1)        # 假裝花 0.1 秒
    return name

async def main():
    t = time.perf_counter()
    many = asyncio.Semaphore(3)         # 2. 通行證 3 張：一起做
    names = await asyncio.gather(*[job(n, many) for n in "ABC"])
    print("2.", names, round(time.perf_counter() - t, 1), "秒")
    t = time.perf_counter()             # 3. 共用 1 張通行證：排隊
    sem = asyncio.Semaphore(1)
    await asyncio.gather(*[job(n, sem) for n in "ABC"])
    print("3.", round(time.perf_counter() - t, 1), "秒")
    limits = {}                         # 4. 每人第一次出現才建
    for who in ["小明", "小華", "小明"]:
        limits.setdefault(who, asyncio.Semaphore(1))
    print("4.", list(limits), len(limits), "個 Semaphore")

asyncio.run(main())                     # 1. 啟動開關（照抄就好）
