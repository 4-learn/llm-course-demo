"""這具壞了：corpses/l26/chat_reply.py

只壞一個地方。修好後輸出要和
demo/chat-routing/chat_reply.py 一模一樣。

原本用途：對話入口把使用者的字正規化、分流、查詢，
每種結果（空白、問不清楚、超出範圍、查到、查無、逾時）
各有一句回覆。後端用 dict 模擬，資料全是合成的。
在 repo 根目錄執行：
    python corpses/l26/chat_reply.py
"""

EVENTS = {"冬季市集": "12/20（六）10-17 點"}  # 模擬後端資料
SLOW = {"跨年晚會"}                     # 模擬：查這些會逾時

REPLIES = {  # 結果 → 回覆模板，{name} {when} 會被填入
    "empty": "請輸入想查的活動，例如：查 冬季市集",
    "ask_name": "想查哪個活動？請給名稱，例如：查 冬季市集",
    "out_of_scope": "我只能查活動時間，例如：查 冬季市集",
    "ok": "{name}：{when}（來源：活動資料庫）",
    "not_found": "找不到「{name}」，請確認名稱",
    "timeout": "查詢沒回應，請稍後再試（不代表沒有{name}）",
}


def lookup(name):  # 模擬後端：三種結果
    if name in SLOW:
        return {"status": "timeout", "name": name}
    if name in EVENTS:
        return {"status": "ok", "name": name,
                "when": EVENTS[name]}
    return {"status": "not_found", "name": name}


def route(message):
    text = message.strip()            # 正規化空白
    if not text:                      # 什麼都沒打
        return {"status": "empty"}
    if text.startswith("查 "):        # 有給名稱才去查
        return lookup(text[2:])
    if "活動" in text:                # 想查但沒說哪個
        return {"status": "ask_name"}
    return {"status": "out_of_scope"}


def reply(message):
    r = route(message)
    return REPLIES[r["status"]].format(**r)  # 結果填模板


for msg in ["   ", "想查活動", "你好", "查  冬季市集",
            "查 夏日祭", "查 跨年晚會"]:
    print(repr(msg), "→", reply(msg))
