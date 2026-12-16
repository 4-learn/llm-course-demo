"""第 12 講 workshop：這支壞了一個地方，修好後輸出要和 demo/rag-taiwan/find_in_wiki.py 一樣。

資料：demo/rag-taiwan/taiwan_transport.jsonl（51 段，17 篇條目）
    取自 Hugging Face 資料集 yuhuanstudio/wikipedia-zh-tw（中文維基百科，CC BY-SA 4.0）
    每段都留著原文網址，回答時附上出處。
不用模型、不用 API key。在 repo 根目錄執行：
    python corpses/l12b/find_in_wiki.py
"""
import json

docs = []
with open("demo/rag-taiwan/taiwan_transport.jsonl",
          encoding="utf-8") as f:
    for line in f:              # 一行一段（第 14 講的 JSONL）
        docs.append(json.loads(line))

KEYWORDS = ["統聯", "國光客運", "普悠瑪",
            "騰雲座艙", "悠遊卡", "鳴日號"]


def pick_keyword(question):     # 跟前面 answer_with_source.py 一樣
    for word in KEYWORDS:
        if word in question:
            return word
    return None


def search(question):
    word = pick_keyword(question)
    return [d for d in docs
            if word in d["text"]]


if __name__ == "__main__":  # 被 import 時不跑示範（照抄就好）
    print(f"讀入 {len(docs)} 段")
    for question in ["統聯客運是什麼？", "騰雲座艙是什麼？", "鳴日號是什麼？", "台東有什麼好玩？"]:
        hits = search(question)
        print("\n問：", question, f"→ 找到 {len(hits)} 段")
        if not hits:                         # 沒證據：不猜、不附來源
            print("  資料不足，請查證。")
            continue
        for d in hits[:2]:                   # 最多列兩段
            print(f"  [{d['source']}] {d['text'][:60]}……")
            print(f"    出處：{d['url']}")
