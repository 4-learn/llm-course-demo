"""把同一批合成網頁，分別交給 demo.py 的抽法和 extract_report.py 的抽法。

demo.py 只看 title/h1/p，不管 <p> 在不在導覽列裡；這支程式讓差別看得見。
不連線、不呼叫模型。在 repo 根目錄執行：
    python demo/html-text-extract/compare_old.py
"""
from html.parser import HTMLParser

from extract_report import extract
from pages import PAGES


class OldExtractor(HTMLParser):  # 和 demo.py 的 TextExtractor 相同
    def __init__(self):
        super().__init__()
        self.parts = []
        self.keep = False

    def handle_starttag(self, tag, attrs):
        if tag in ("title", "p", "h1"):
            self.keep = True

    def handle_endtag(self, tag):
        if tag in ("title", "p", "h1"):
            self.keep = False

    def handle_data(self, data):
        if self.keep and data.strip():
            self.parts.append(data.strip())


for url, html in PAGES:
    old = OldExtractor()
    old.feed(html)
    print(url)
    print("  demo.py 抽法：", old.parts)
    print("  新抽法：      ", extract(url, html)["lines"])
