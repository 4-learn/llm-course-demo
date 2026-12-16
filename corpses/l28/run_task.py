"""這具壞了：corpses/l28/run_task.py

只壞一個地方。修好後，輸出要和
demo/synthetic-page-check/run_task.py 逐字相同。
在 repo 根目錄執行：
    python corpses/l28/run_task.py
"""
from html.parser import HTMLParser
from urllib.parse import urlparse
from urllib.robotparser import RobotFileParser

ROBOTS_TXT = """User-agent: *
Disallow: /member/
Crawl-delay: 5"""

SITE = {
    "https://example.org/news/1": (200, "<nav>Menu</nav><p>公開公告</p>"),
    "https://example.org/news/2": (200, "<nav>Menu</nav>"),
    "https://example.org/member/me": (200, "<p>會員資料</p>"),
    "https://example.com/ads": (200, "<p>別人的網站</p>"),
    "https://example.org/news/3": (429, "Too Many Requests"),
    "https://example.org/news/4": (200, "<p>第四則公告</p>"),
}

TASK = {                               # 人寫好、人審過的規格
    "allowed_hosts": {"example.org"},  # 核准網域
    "max_pages": 3,                    # 最多真的抓幾頁
    "stop_on": {401, 403, 429},        # 遇到就整個停
}

class Paragraphs(HTMLParser):          # 和 demo.py 相同：只收 <p> 的字
    def __init__(self):
        super().__init__()
        self.in_p, self.text = False, []

    def handle_starttag(self, tag, attrs):
        self.in_p = tag == "p"

    def handle_endtag(self, tag):
        if tag == "p":
            self.in_p = False

    def handle_data(self, data):
        if self.in_p and data.strip():
            self.text.append(data.strip())


def has_body(html):
    parser = Paragraphs()
    parser.feed(html)
    return bool(parser.text)           # 有沒有任何 <p> 正文


robots = RobotFileParser()
robots.parse(ROBOTS_TXT.splitlines())


def run(urls):
    log, fetched = [], 0
    for url in urls:
        host = urlparse(url).hostname      # 網址裡的網域
        if host not in TASK["allowed_hosts"]:
            log.append((url, "略過：不在核准網域"))
            continue
        if not robots.can_fetch("*", url):
            log.append((url, "略過：robots 不允許"))
            continue
        if fetched >= TASK["max_pages"]:
            log.append((url, "停止：已達頁數上限"))
            break
        status, html = SITE[url]           # 模擬「抓一頁」
        fetched += 1
        if status in TASK["stop_on"]:
            log.append((url, f"停止：HTTP {status}"))
            continue                       # 不重試、不換工具繞過
        log.append((url, "成功" if has_body(html)
                    else "無正文（有權限，但沒內容）"))
    return log, fetched


if __name__ == "__main__":
    log, fetched = run(list(SITE))
    for url, state in log:
        print(url, "→", state)
    print("實際抓取：", fetched, "頁；清單共", len(SITE), "個網址")
