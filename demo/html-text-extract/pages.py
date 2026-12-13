"""兩個合成網頁（不連線）：給 extract_report.py、compare_old.py、ask_model.py 共用。

網址是假的（example.org 是保留給範例用的網域），內容是合成文字。
"""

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
