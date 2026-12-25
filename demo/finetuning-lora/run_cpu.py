"""第 14 講：LoRA 主線（Windows、Linux、Mac 都能跑）——用 Hugging Face peft 在 CPU 上訓練。

和 run.py（MLX，只有 Apple Silicon Mac）同一份資料、同一個模型、同樣的 LoRA 設定。
先跑 run.py check、run.py download（這兩步不用 MLX），再在 repo 根目錄執行：
    python demo/finetuning-lora/run_cpu.py base             # 先考原模型（第 1 關的基線）
    python demo/finetuning-lora/run_cpu.py train            # 訓練 LoRA → .lora14/adapter-cpu/
    python demo/finetuning-lora/run_cpu.py adapter          # 貼上修正貼重考（加 --exam30 考 30 題）
    python demo/finetuning-lora/run_cpu.py merge            # 第 7 關：融合 → .lora14/fused/
    python demo/finetuning-lora/run_cpu.py train-full       # 隱藏關：全量微調 → .lora14/full-cpu/
    python demo/finetuning-lora/run_cpu.py full             # 考全量微調後的模型
融合後接 fuse.py 的 gguf、ollama 兩步，和 Mac 一樣。
"""
import argparse
import json
import random
import resource
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = HERE / "data"
WORK = Path(".lora14")
MODEL = WORK / "model"          # run.py download 下載的原模型
ADAPTER = WORK / "adapter-cpu"  # CPU 練出來的修正貼（不覆蓋 Mac 的 adapter/）
FULL = WORK / "full-cpu"        # 隱藏關：全量微調後的整個模型
FUSED = WORK / "fused"          # 融合後的模型，fuse.py gguf 從這裡接手

# 和 run.py（MLX）對齊：rank 8、最後 8 層、7 種投影層、scale 20（= alpha 160 ÷ rank 8）
LORA = dict(r=8, lora_alpha=160, lora_dropout=0.0,
            target_modules=["q_proj", "k_proj", "v_proj", "o_proj",
                            "gate_proj", "up_proj", "down_proj"])


def load_rows(name):
    return [json.loads(line)["messages"]
            for line in (DATA / f"{name}.jsonl").read_text(encoding="utf-8").splitlines()]


def train(steps, seed, full=False):
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer

    out = FULL if full else ADAPTER
    if out.exists():
        raise SystemExit(f"{out} 已存在。請改名備份後再重跑；此程式不覆寫。")
    torch.manual_seed(seed)
    random.seed(seed)
    tok = AutoTokenizer.from_pretrained(MODEL)
    model = AutoModelForCausalLM.from_pretrained(MODEL, dtype=torch.float32)
    if full:  # 全量微調：改整個模型；和 MLX-LM 的 full 一樣，詞嵌入表不動
        model.get_input_embeddings().weight.requires_grad = False
    else:     # LoRA：原模型凍結，只在最後 8 層加修正貼
        from peft import LoraConfig, get_peft_model
        n = model.config.num_hidden_layers
        model = get_peft_model(model, LoraConfig(**LORA, task_type="CAUSAL_LM",
                                                 layers_to_transform=list(range(n - 8, n))))
    trainable = sum(p.numel() for p in model.parameters() if p.requires_grad)
    total = sum(p.numel() for p in model.parameters())
    print(f"Trainable parameters: {100 * trainable / total:.3f}%（{trainable:,} 個）")

    def encode(msgs):  # 只對答案算 loss（mask prompt，和 MLX 一樣；照抄就好）
        prompt = tok.apply_chat_template(msgs[:1], tokenize=False, add_generation_prompt=True)
        whole = tok.apply_chat_template(msgs, tokenize=False)
        p, f = tok(prompt)["input_ids"], tok(whole)["input_ids"]
        return f, [-100] * len(p) + f[len(p):]

    def batch(rows):  # 補齊長度（照抄就好）
        size = max(len(ids) for ids, _ in rows)
        pad = lambda xs, v: xs + [v] * (size - len(xs))
        return (torch.tensor([pad(ids, tok.pad_token_id) for ids, _ in rows]),
                torch.tensor([pad([1] * len(ids), 0) for ids, _ in rows]),
                torch.tensor([pad(lab, -100) for _, lab in rows]))

    train_rows = [encode(m) for m in load_rows("train")]
    valid_rows = [encode(m) for m in load_rows("valid")]
    opt = torch.optim.Adam([p for p in model.parameters() if p.requires_grad], lr=1e-4)
    order, t0 = [], time.time()
    model.train()
    for step in range(1, steps + 1):
        if len(order) < 3:                                   # 24 筆洗牌後輪流用
            order += random.sample(range(len(train_rows)), len(train_rows))
        ids, mask, labels = batch([train_rows[order.pop(0)] for _ in range(3)])
        loss = model(input_ids=ids, attention_mask=mask, labels=labels).loss
        loss.backward()
        opt.step()
        opt.zero_grad()
        if step == 1 or step % 20 == 0 or step == steps:
            model.eval()
            with torch.no_grad():
                ids, mask, labels = batch(valid_rows)
                val = model(input_ids=ids, attention_mask=mask, labels=labels).loss.item()
            model.train()
            print(f"第 {step} 步：train loss {loss.item():.3f}，val loss {val:.3f}，{time.time() - t0:.0f} 秒")
    model.save_pretrained(out)
    if full:
        tok.save_pretrained(out)
    size = sum(f.stat().st_size for f in out.glob("*.safetensors"))
    unit = 1 if sys.platform == "darwin" else 1024              # macOS 單位是 bytes，Linux 是 KB
    peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * unit / 1024 ** 3
    print(f"訓練約 {time.time() - t0:.0f} 秒；記憶體最高約 {peak:.1f} GB；"
          f"{'整個模型' if full else '修正貼'} {size:,} bytes")


def load_model(kind):
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer
    tok = AutoTokenizer.from_pretrained(MODEL)
    path = {"fused": FUSED, "full": FULL}.get(kind, MODEL)
    model = AutoModelForCausalLM.from_pretrained(path)
    if kind == "adapter":
        from peft import PeftModel
        model = PeftModel.from_pretrained(model, ADAPTER)  # 原模型＋修正貼
    model.eval()
    return model, tok, torch


def evaluate(kind, name):
    model, tok, torch = load_model(kind)
    print({"base": "原模型（基線）", "adapter": "載入修正貼", "fused": "融合後的模型",
           "full": "全量微調後的模型"}[kind])
    ok = 0
    for user, answer in load_rows(name):
        text = tok.apply_chat_template([user], tokenize=False, add_generation_prompt=True)
        inputs = tok(text, return_tensors="pt")
        with torch.no_grad():
            out = model.generate(**inputs, max_new_tokens=16, do_sample=False)
        got = tok.decode(out[0][inputs["input_ids"].shape[1]:], skip_special_tokens=True).strip()
        ok += got == answer["content"]
        print(f"{user['content'].splitlines()[-1]}｜預期 {answer['content']}｜輸出 {got!r}")
    print(f"完全相符：{ok}/{len(load_rows(name))}")


def merge():
    from transformers import AutoTokenizer
    model, _, _ = load_model("adapter")
    if FUSED.exists():
        raise SystemExit(f"{FUSED} 已存在。請改名備份後再重跑。")
    model.merge_and_unload().save_pretrained(FUSED)      # 把修正貼印進原模型
    AutoTokenizer.from_pretrained(MODEL).save_pretrained(FUSED)
    print(f"融合完成：{FUSED}（接著跑 fuse.py gguf、fuse.py ollama）")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("step", choices=["base", "train", "adapter", "merge", "fused",
                                         "train-full", "full"])
    parser.add_argument("--steps", type=int, default=120, help="訓練步數（CPU 預設 120）")
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--exam30", action="store_true", help="改考 30 題")
    args = parser.parse_args()
    if not (MODEL / "config.json").is_file():
        parser.error("找不到本機模型，請先執行 python demo/finetuning-lora/run.py download")
    if args.step in ("train", "train-full"):
        train(args.steps, args.seed, full=args.step == "train-full")
    elif args.step == "merge":
        merge()
    else:
        evaluate(args.step, "exam30" if args.exam30 else "test")


if __name__ == "__main__":
    main()
