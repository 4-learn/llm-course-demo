"""第 14 講第 1～3 關：同一個 0.5B 小模型、同一份考卷，換三種「問法」。

① 不給提示：什麼都不加（第 1 關）
② 提示詞：把館內代碼表直接寫進提示詞（第 2 關）
③ RAG：先從 24 筆訓練資料找最像的 3 筆，當範例放進提示詞，再問（第 3 關）
用第 03 講的 transformers 在 CPU 跑，Windows、Linux、Mac 都能用。
先跑過 run.py download。在 repo 根目錄執行：
    python demo/finetuning-lora/compare.py            # 原 6 題
    python demo/finetuning-lora/compare.py --exam30   # 30 題
對照組：換成第 13 講 Ollama 上較大的模型（要開著 Ollama），用 OpenAI SDK 問：
    python demo/finetuning-lora/compare.py --ollama qwen3:4b-instruct --exam30
"""
import argparse
import json
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
MODEL = Path(".lora14/model")          # run.py download 下載的 0.5B 原模型
RULES = "館內代碼表：要借書、借出 → LIB-A；要還書、歸還 → LIB-B；書被借走、要預約或排隊等書 → LIB-C。"
METHODS = ("不給提示", "提示詞", "RAG")


def rows(split):
    out = []
    for line in (HERE / "data" / f"{split}.jsonl").read_text(encoding="utf-8").splitlines():
        user, answer = json.loads(line)["messages"]
        out.append((user["content"], answer["content"]))
    return out


def overlap(a, b):  # 兩句共有幾個「相同的字」，越多代表越像
    return len(set(a) & set(b))


def build(method, question, train):
    if method == "不給提示":           # 第 1 關：直接問
        return question
    if method == "提示詞":             # 第 2 關：規則寫進提示詞
        return f"{RULES}\n{question}"
    if method == "RAG":                # 第 3 關：簡化版 RAG（先找資料，再請模型回答，第 11 講）
        # ① 找：每筆訓練資料和這題比「相同的字有幾個」
        #    （簡化版；第 12 講用 embedding 比意思，原理一樣，只是找得更準）
        scored = [(overlap(q, question), q, a) for q, a in train]
        # ② 排：最像的排前面（分數一樣時，維持原本順序）
        scored.sort(key=lambda s: s[0], reverse=True)
        # ③ 取：最像的 3 筆
        near = scored[:3]
        # ④ 放進提示詞：把這 3 筆排成「留言：…代碼：…」當參考資料，再接上題目
        shots = "\n".join(f"留言：{q.splitlines()[-1]}\n代碼：{a}" for _, q, a in near)
        return f"參考下面幾筆已分類的留言，只回代碼。\n{shots}\n{question}"
    return question


def local(test, train):
    """0.5B 小模型，用 transformers 在 CPU 上跑（第 03 講學過的寫法）。"""
    from transformers import AutoModelForCausalLM, AutoTokenizer
    if not (MODEL / "config.json").is_file():
        raise SystemExit("找不到本機模型，請先執行 python demo/finetuning-lora/run.py download")
    tok = AutoTokenizer.from_pretrained(MODEL)
    model = AutoModelForCausalLM.from_pretrained(MODEL)
    for method in METHODS:
        ok, t0 = 0, time.time()
        for question, expected in test:
            text = tok.apply_chat_template([{"role": "user", "content": build(method, question, train)}],
                                           tokenize=False, add_generation_prompt=True)
            inputs = tok(text, return_tensors="pt")
            out = model.generate(**inputs, max_new_tokens=16, do_sample=False)  # 每次一樣
            got = tok.decode(out[0][inputs["input_ids"].shape[1]:], skip_special_tokens=True).strip()
            ok += got == expected
        print(f"0.5B｜{method:<4}｜{ok}/{len(test)}｜{len(test)} 題共 {time.time() - t0:.1f} 秒")


def ollama(model, test, train):
    """對照組：第 13 講的 Ollama，用第 05 講的 OpenAI SDK 問。"""
    from openai import OpenAI
    client = OpenAI(base_url="http://127.0.0.1:11434/v1", api_key="ollama", max_retries=0)
    for method in METHODS:
        ok, t0 = 0, time.time()
        for question, expected in test:
            reply = client.chat.completions.create(
                model=model, temperature=0,                     # 溫度 0：每次一樣
                messages=[{"role": "user", "content": build(method, question, train)}])
            ok += reply.choices[0].message.content.strip() == expected
        print(f"{model}｜{method:<4}｜{ok}/{len(test)}｜{len(test)} 題共 {time.time() - t0:.1f} 秒")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ollama", help="改用 Ollama 上的模型（例如 qwen3:4b-instruct）")
    parser.add_argument("--exam30", action="store_true", help="改考 30 題")
    args = parser.parse_args()
    train, test = rows("train"), rows("exam30" if args.exam30 else "test")
    if args.ollama:
        ollama(args.ollama, test, train)
    else:
        local(test, train)


if __name__ == "__main__":
    main()
