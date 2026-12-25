"""第 14 講對照：同一個小模型、同 6 題，用「提示詞」「RAG」「LoRA」各做一次。

① 提示詞：把館內代碼表直接寫進提示詞
② RAG：從 24 筆訓練資料找最像的 3 筆，當範例放進提示詞（找法用字元重疊，不用 API）
（另有「不給提示」：什麼都不加，就是第 1 關）
③ LoRA：用 run.py train 練好的 adapter，提示詞什麼都不給
需要先跑過 run.py download 和 run.py train（同一個 --work）。在 repo 根目錄執行：
    python demo/finetuning-lora/compare.py
    python demo/finetuning-lora/compare.py --exam30   # 改考 30 題加考集
沒有 Mac（Linux／Windows）：第 1～3 關用 transformers 在 CPU 跑，同一個 0.5B 模型：
    python demo/finetuning-lora/compare.py --cpu --exam30
對照組：換成第 13 講 Ollama 上較大的模型，只比「不給提示／提示詞／RAG」（不能掛 adapter）：
    python demo/finetuning-lora/compare.py --ollama qwen3:4b-instruct
"""
import argparse
import json
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
RULES = "館內代碼表：要借書、借出 → LIB-A；要還書、歸還 → LIB-B；書被借走、要預約或排隊等書 → LIB-C。"


def rows(split):
    out = []
    for line in (HERE / "data" / f"{split}.jsonl").read_text(encoding="utf-8").splitlines():
        user, answer = json.loads(line)["messages"]
        out.append((user["content"], answer["content"]))
    return out


def overlap(a, b):  # 兩句共有幾個不同的字（照抄就好）
    return len(set(a) & set(b))


def build(method, question, train):
    if method == "不給提示":
        return question
    if method == "提示詞":
        return f"{RULES}\n{question}"
    if method == "RAG":
        near = sorted(train, key=lambda t: overlap(t[0], question), reverse=True)[:3]
        shots = "\n".join(f"留言：{q.splitlines()[-1]}\n代碼：{a}" for q, a in near)
        return f"參考下面幾筆已分類的留言，只回代碼。\n{shots}\n{question}"
    return question  # LoRA：什麼都不加


def ollama(model, test, train):
    import urllib.request
    for method in ("不給提示", "提示詞", "RAG"):
        ok, t0 = 0, time.time()
        for question, expected in test:
            content = build(method, question, train)
            body = json.dumps({"model": model, "stream": False, "options": {"temperature": 0},
                               "messages": [{"role": "user", "content": content}]}).encode()
            req = urllib.request.Request("http://127.0.0.1:11434/api/chat", body,
                                         {"Content-Type": "application/json"})
            got = json.load(urllib.request.urlopen(req, timeout=120))["message"]["content"].strip()
            ok += got == expected
        print(f"{model}｜{method:<4}｜{ok}/{len(test)}｜{len(test)} 題共 {time.time() - t0:.1f} 秒")


def cpu(test, train):
    """第 1～3 關不用訓練，沒有 Mac 也能跑：同一個 0.5B 模型，改用 transformers 在 CPU 上算。"""
    from transformers import AutoModelForCausalLM, AutoTokenizer
    model_id = "Qwen/Qwen2.5-0.5B-Instruct"              # 第 03 講下載過的同一個模型
    tok = AutoTokenizer.from_pretrained(model_id)
    model = AutoModelForCausalLM.from_pretrained(model_id)
    for method in ("不給提示", "提示詞", "RAG"):
        ok, t0 = 0, time.time()
        for question, expected in test:
            text = tok.apply_chat_template([{"role": "user", "content": build(method, question, train)}],
                                           tokenize=False, add_generation_prompt=True)
            inputs = tok(text, return_tensors="pt")
            out = model.generate(**inputs, max_new_tokens=16, do_sample=False)  # 每次一樣
            got = tok.decode(out[0][inputs["input_ids"].shape[1]:], skip_special_tokens=True).strip()
            ok += got == expected
        print(f"CPU 0.5B｜{method:<4}｜{ok}/{len(test)}｜{len(test)} 題共 {time.time() - t0:.1f} 秒")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--work", type=Path, default=Path(".lora14"))
    parser.add_argument("--ollama", help="改用 Ollama 上的模型（例如 qwen3:4b-instruct）")
    parser.add_argument("--exam30", action="store_true", help="改考 30 題加考集")
    parser.add_argument("--cpu", action="store_true",
                        help="沒有 Mac：用 transformers 在 CPU 跑第 1～3 關（不含 LoRA）")
    args = parser.parse_args()
    train, test = rows("train"), rows("exam30" if args.exam30 else "test")
    if args.ollama:
        ollama(args.ollama, test, train)
        return
    if args.cpu:
        cpu(test, train)
        return
    from mlx_lm import generate, load
    from mlx_lm.sample_utils import make_sampler

    work = args.work.resolve()
    base = load(str(work / "model"))
    tuned = load(str(work / "model"), adapter_path=str(work / "adapter"))
    for method, (model, tok) in (("不給提示", base), ("提示詞", base), ("RAG", base), ("LoRA", tuned)):
        ok, chars, t0 = 0, 0, time.time()
        for question, expected in test:
            content = build(method, question, train)
            chars += len(content)
            prompt = tok.apply_chat_template([{"role": "user", "content": content}],
                                             tokenize=False, add_generation_prompt=True)
            got = generate(model, tok, prompt=prompt, max_tokens=16, sampler=make_sampler(temp=0)).strip()
            ok += got == expected
        print(f"{method:<4}｜{ok}/{len(test)}｜提示詞平均 {chars // len(test)} 字｜{len(test)} 題共 {time.time() - t0:.1f} 秒")


if __name__ == "__main__":
    main()
