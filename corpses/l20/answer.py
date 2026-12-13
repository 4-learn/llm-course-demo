"""這具壞了：corpses/l20/answer.py

只壞一個地方。修好後輸出要和
demo/verified-answer/answer.py 一模一樣。

原本用途：Agent 查到的來源只是候選：程式挑出可信、最新的一筆再回答。

規則：只採用官方來源；有好幾筆就用日期最新的；
沒有官方來源就說「尚未查證」，不把傳言寫成事實。
資料全是合成的，example.org 是示意網址。在 repo 根目錄執行：
    python corpses/l20/answer.py
"""

SOURCES = [  # 模擬：搜尋工具回傳的候選來源
    {"id": "S1", "who": "市府公告", "official": True,
     "date": "11-01", "time": "上午十點"},
    {"id": "S2", "who": "社群貼文", "official": False,
     "date": "11-03", "time": "下午兩點"},
    {"id": "S3", "who": "市府更正", "official": True,
     "date": "11-05", "time": "下午三點"},
]


def answer(sources):
    ok = [s for s in sources if s["official"]]  # 只留官方
    if not ok:
        return "尚未查證：目前沒有官方來源"
    best = sorted(ok, key=lambda s: s["date"])[0]   # 最新
    src = f"{best['id']} {best['who']}"           # 附上來源
    return f"活動{best['time']}開始（{src}）"


print("全部來源：", answer(SOURCES))
print("拿掉更正：", answer(SOURCES[:2]))
print("只有傳言：", answer([SOURCES[1]]))
