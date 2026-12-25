"""第 14 講第 1～3 關：同一個 0.5B 小模型、同一份考卷，換三種「問法」。

① 不給提示：什麼都不加（第 1 關）
② 提示詞：把館內代碼表直接寫進提示詞（第 2 關）
③ RAG：先從 24 筆訓練資料找最像的 3 筆，當範例放進提示詞，再問（第 3 關）
用第 03 講的 transformers 在 CPU 跑，所有電腦都能用。先跑過 download.py。
在 repo 根目錄執行（30 題每種做法約 1.5 分鐘）：
    python demo/finetuning-lora/compare.py
"""
from _tools import answer, load_model, load_rows

# ---------- 設定 ----------
EXAM30 = False     # False：原 6 題；True：30 題
OLLAMA = ""        # 對照組：填 "qwen3:4b-instruct" 改問第 13 講 Ollama 上的大模型（要開著 Ollama）
# --------------------------

RULES = "館內代碼表：要借書、借出 → LIB-A；要還書、歸還 → LIB-B；書被借走、要預約或排隊等書 → LIB-C。"


def overlap(a, b):
    """兩句共有幾個「相同的字」，越多代表越像。"""
    return len(set(a) & set(b))


def build(method, question, train):
    if method == "不給提示":           # 第 1 關：直接問
        return question
    if method == "提示詞":             # 第 2 關：規則寫進提示詞
        return RULES + "\n" + question
    # 第 3 關：簡化版 RAG（先找資料，再請模型回答，第 11 講）
    # ① 找：每筆訓練資料和這題比「相同的字有幾個」
    #    （簡化版；第 12 講用 embedding 比意思，原理一樣，只是找得更準）
    scored = []
    for q, a in train:
        scored.append((overlap(q, question), q, a))
    # ② 排：最像的排前面（分數一樣時，維持原本順序）
    scored.sort(key=lambda s: s[0], reverse=True)
    # ③ 取：最像的 3 筆
    near = scored[:3]
    # ④ 放進提示詞：把這 3 筆排成「留言：…代碼：…」當參考資料，再接上題目
    shots = ""
    for score, q, a in near:
        if shots:
            shots += "\n"
        shots += "留言：" + q.splitlines()[-1] + "\n代碼：" + a
    return "參考下面幾筆已分類的留言，只回代碼。\n" + shots + "\n" + question


train = load_rows("train")
if EXAM30:
    test = load_rows("exam30")
else:
    test = load_rows("test")

if OLLAMA:                                             # 對照組：第 05 講的 OpenAI SDK
    from openai import OpenAI
    client = OpenAI(base_url="http://127.0.0.1:11434/v1", api_key="ollama", max_retries=0)
else:
    model = load_model()                               # 0.5B 小模型

for method in ["不給提示", "提示詞", "RAG"]:
    ok = 0
    for question, expected in test:
        prompt = build(method, question, train)
        if OLLAMA:
            reply = client.chat.completions.create(
                model=OLLAMA, temperature=0,
                messages=[{"role": "user", "content": prompt}])
            got = reply.choices[0].message.content.strip()
        else:
            got = answer(model, prompt)
        if got == expected:
            ok += 1
    who = OLLAMA if OLLAMA else "0.5B"
    print(f"{who}｜{method}｜{ok}/{len(test)}")
