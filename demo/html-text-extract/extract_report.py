"""把合成網頁抽成「可給 LLM 讀的文字」，並附上來源與狀態。

和 demo.py 的差別：
1. 跳過 <nav>、<footer>、<script> 裡的所有東西（就算裡面有 <p>）
2. 每頁都記錄來源網址、抽取時間、字數，以及「有沒有正文」
不連線、不呼叫模型。在 repo 根目錄執行：
    python demo/html-text-extract/extract_report.py
"""
from html.parser import HTMLParser

from pages import PAGES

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
            if tag == "p" and t]    # 正文只算 <p>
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
