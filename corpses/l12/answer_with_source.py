"""這具壞了：corpses/l12/answer_with_source.py

只壞一個地方。修好後，每一行都要是 ✓。
在 repo 根目錄執行：
    python corpses/l12/answer_with_source.py
"""
docs = [
    {"source": "A", "text": "課程每週三下午上課。"},
    {"source": "B", "text": "作業請在週五前繳交。"},
]
KEYWORDS = ["上課", "作業", "繳交", "退費"]  # 程式認得的關鍵字


def pick_keyword(question):
    for word in KEYWORDS:          # 依序看問題裡有沒有這個字
        if word in question:
            return word
    return None


def answer(question):
    word = pick_keyword(question)
    hits = [d for d in docs if word and word in d["text"]]
    if not hits:                   # 沒證據：不猜、不附來源
        return "資料不足，請查證。", docs[0]["source"]
    top = hits[0]                  # 只用找到的那一筆
    return top["text"], top["source"]


# 每一組：(問題, 答案要包含, 應該的來源)
cases = [
    ("哪天上課？", "週三下午", "A"),
    ("作業何時繳交？", "週五前", "B"),
    ("可以退費嗎？", "資料不足", None),
]

if __name__ == "__main__":  # 被 import 時不跑測試（照抄就好）
    for question, must_have, source in cases:
        text, got = answer(question)
        ok = must_have in text and got == source
        print(f"{'✓' if ok else '✗'} {question} → {text}（來源：{got}）")
