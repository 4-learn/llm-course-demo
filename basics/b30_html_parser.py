"""basics/b30_html_parser.py：最小範例。

新工具：html.parser.HTMLParser（標準函式庫）
它會從頭讀 HTML，每遇到「開始標籤、文字、結束標籤」就呼叫一次對應的函式。
只處理字串，不會連線。在 repo 根目錄執行：
    python basics/b30_html_parser.py
"""

from html.parser import HTMLParser  # 標準函式庫，不用安裝


class Show(HTMLParser):  # 以 HTMLParser 為底，改寫三個函式（照抄就好）
    def handle_starttag(self, tag, attrs):  # 遇到 <tag>
        print("開始", tag, attrs)

    def handle_data(self, data):  # 遇到標籤之間的文字
        print("文字", repr(data))

    def handle_endtag(self, tag):  # 遇到 </tag>
        print("結束", tag)


html = '<h1>活動</h1><p>週五<a href="/sign">報名</a></p>'
Show().feed(html)  # feed：把 HTML 字串餵進去
