"""basics/b29_robots_break.py：最小範例。

新工具：
1. urllib.robotparser.RobotFileParser：讀 robots.txt 規則，問「這個網址准不准抓」
2. break：在迴圈裡「立刻停下、後面都不做」（continue 只是跳過這一圈）
robots.txt 是寫在程式裡的合成文字，不連線。在 repo 根目錄執行：
    python basics/b29_robots_break.py
"""
from urllib.robotparser import RobotFileParser  # 標準函式庫

rules = """User-agent: *
Disallow: /member/
Crawl-delay: 5"""

robots = RobotFileParser()
robots.parse(rules.splitlines())  # 一行一行交給它（不連線）
print("1.", robots.can_fetch("*", "https://example.org/news/1"))
print("2.", robots.can_fetch("*", "https://example.org/member/me"))
print("3.", robots.crawl_delay("*"))  # 每次請求至少隔幾秒

# break 和 continue 的差別
for status in [200, 429, 200]:
    if status == 429:
        print("4. continue：跳過這一圈")
        continue
    print("4.", status)
for status in [200, 429, 200]:
    if status == 429:
        print("5. break：停下，後面都不做")
        break
    print("5.", status)
