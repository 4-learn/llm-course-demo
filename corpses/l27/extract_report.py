"""這具壞了：corpses/l27/extract_report.py

只壞一個地方。修好後，輸出要和
demo/html-text-extract/extract_report.py 逐字相同。
在 repo 根目錄執行：
    python corpses/l27/extract_report.py
"""
from html.parser import HTMLParser

PAGES = [
    ("https://example.org/news/1",
     "<html><head><title>公告</title>"
     "<script>track('visit')</script></head><body>"
     "<nav><p>首頁</p><p>最新消息</p><p>聯絡我們</p></nav>"
     "<h1>活動通知</h1>"
     "<p>本週<strong>五</strong>下午兩點舉辦講座。</p>"
     "<p>地點：三樓會議室。</p>"
     "<footer><p>版權所有</p></footer></body></html>"),
    ("https://example.org/news/2",
     "<html><head><title>公告</title></head><body>"
     "<nav><p>首頁</p><p>最新消息</p></nav>"
     "</body></html>"),
]

KEEP = {"title", "h1", "p"}             # 要留下的標籤
SKIP = {"nav", "footer", "script"}      # 整塊跳過的標籤


class Extractor(HTMLParser):
    def __init__(self):
        super().__init__()
        self.lines, self.now = [], None  # now：正在收的那一行
        self.skip = 0                    # 目前在幾層 SKIP 裡面

    def handle_starttag(self, tag, attrs):
        if tag in SKIP:
            self.skip += 1              # 進入跳過區
        elif tag in KEEP and self.skip == 0:
            self.now = []               # 開始收一行

    def handle_endtag(self, tag):
        if tag in SKIP:
            self.skip -= 1               # 離開要跳過的區塊
        elif tag in KEEP and self.now is not None:
            self.lines.append((tag, "".join(self.now).strip()))
            self.now = None              # 這一行收完

    def handle_data(self, data):
        if self.now is not None:
            self.now.append(data)       # <strong> 也收


def extract(url, html, fetched="2026-12-13"):  # 示範用固定日期
    parser = Extractor()
    parser.feed(html)
    body = [t for tag, t in parser.lines
            if t]                   # 正文只算 <p>
    return {
        "source": url,                   # 從哪裡來
        "fetched": fetched,              # 什麼時候抽的
        "lines": [t for tag, t in parser.lines if t],
        "html_chars": len(html),
        "text_chars": sum(len(t) for tag, t in parser.lines),
        "status": "ok" if body
                  else "抽取不足：沒有正文",
    }


if __name__ == "__main__":
    for url, html in PAGES:
        r = extract(url, html)
        print(r["source"], r["fetched"], r["status"])
        print("  字數：HTML", r["html_chars"], "→ 文字", r["text_chars"])
        for line in r["lines"]:
            print("  |", line)
