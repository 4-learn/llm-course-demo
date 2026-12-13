"""合成網站（不連線）：網址 → (HTTP 狀態碼, HTML)。給 run_task.py、ask_model.py 共用。

example.org / example.com 是保留給範例用的網域，內容是合成文字。
"""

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
