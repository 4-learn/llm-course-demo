"""第 14 講：用 MLX-LM 在 Apple Silicon Mac 重現本機微調——LoRA 和全量微調各跑一次。"""

import argparse
import json
import os
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = HERE / "data"
MODEL_ID = "Qwen/Qwen2.5-0.5B-Instruct"
REVISION = "7ae557604adf67be50417f59c2c2f167def9a775"
LABELS = {"LIB-A", "LIB-B", "LIB-C"}
COUNTS = {"train": 24, "valid": 3, "test": 6}


def read_data():
    """每列限一個 user 和一個 assistant；三個檔案不共用完全相同的題目。"""
    seen = set()
    result = {}
    for split, expected_count in COUNTS.items():
        rows = []
        path = DATA / f"{split}.jsonl"
        for no, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            try:
                row = json.loads(line)
                user, answer = row["messages"]
                prompt = user["content"]
                code = answer["content"]
                if user["role"] != "user" or answer["role"] != "assistant":
                    raise ValueError("角色應依序為 user、assistant")
                if not isinstance(prompt, str) or not prompt.strip() or code not in LABELS:
                    raise ValueError("空題目或不合法的答案")
                if prompt.strip() in seen:
                    raise ValueError("出現重複題目")
            except (KeyError, TypeError, ValueError) as err:
                raise SystemExit(f"{path.name}:{no}: {err}") from err
            seen.add(prompt.strip())
            rows.append((user, code))
        if len(rows) != expected_count:
            raise SystemExit(f"{split}: 需要 {expected_count} 筆，讀到 {len(rows)} 筆")
        result[split] = rows
        print(f"{split}: {len(rows)} 筆")
    return result


def fetch(work):
    from huggingface_hub import snapshot_download

    work.mkdir(parents=True, exist_ok=True)
    model = snapshot_download(
        MODEL_ID,
        revision=REVISION,
        token=False,
        local_dir=work / "model",
        allow_patterns=["*.json", "*.safetensors", "*.txt", "*.jinja"],
    )
    print(f"模型已存到 {model}")


def train(work, full=False):
    # full=True：全量微調（改整個模型的權重）；其他設定和 LoRA 完全相同，才比得出差別
    adapter = work / ("full" if full else "adapter")
    if adapter.exists():
        raise SystemExit(f"{adapter} 已存在。請保留或移走舊結果，再重跑；此程式不覆寫。")
    args = [
        "--model", str(work / "model"), "--data", str(DATA),
        "--train", "--fine-tune-type", "full" if full else "lora", "--mask-prompt",
        "--iters", "360", "--num-layers", "-1" if full else "8", "--batch-size", "3",
        "--learning-rate", "0.0001", "--max-seq-length", "128",
        "--steps-per-report", "60", "--steps-per-eval", "120",
        "--val-batches", "-1", "--save-every", "360", "--seed", "42",
        "--adapter-path", str(adapter),
    ]
    cli = Path(sys.executable).with_name("mlx_lm.lora")
    start = time.time()
    subprocess.run([str(cli), *args], check=True)
    weights = adapter / "adapters.safetensors"
    print(f"訓練約 {time.time() - start:.0f} 秒；產物 {weights.name}（{weights.stat().st_size:,} bytes）")


def evaluate(work, rows, with_adapter=None):
    from mlx_lm import generate, load
    from mlx_lm.sample_utils import make_sampler

    adapter = str(work / with_adapter) if with_adapter else None
    model, tokenizer = load(str(work / "model"), adapter_path=adapter)
    print({"adapter": "載入 LoRA adapter", "full": "載入全量微調的權重"}.get(with_adapter, "原模型（基線）"))
    correct = 0
    for user, expected in rows:
        # 只傳 user；assistant 的標準答案只在評分時使用。
        prompt = tokenizer.apply_chat_template([user], tokenize=False, add_generation_prompt=True)
        got = generate(model, tokenizer, prompt=prompt, max_tokens=16,
                       sampler=make_sampler(temp=0)).strip()
        correct += got == expected
        print(f"{user['content'].splitlines()[-1]}｜預期 {expected}｜輸出 {got!r}")
    print(f"完全相符：{correct}/{len(rows)}")


def exam30():
    """加考 30 題：每類 10 題，和 train／valid／test 都不重複。"""
    rows = []
    for line in (DATA / "exam30.jsonl").read_text(encoding="utf-8").splitlines():
        user, answer = json.loads(line)["messages"]
        rows.append((user, answer["content"]))
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("step", choices=["check", "download", "base", "train", "adapter",
                                         "train-full", "full"])
    parser.add_argument("--work", type=Path, default=Path(".lora14"))
    parser.add_argument("--exam30", action="store_true",
                        help="另外考 30 題加考集（exam30.jsonl，沒參與訓練與挑設定）")
    args = parser.parse_args()
    work = args.work.resolve()
    os.environ["HF_HUB_DISABLE_TELEMETRY"] = "1"
    os.environ["HF_HUB_DISABLE_IMPLICIT_TOKEN"] = "1"
    if args.step == "download":
        fetch(work)
        return
    rows = read_data()
    if args.step == "check":
        return
    if not (work / "model" / "config.json").is_file():
        parser.error("找不到本機模型，請先執行 download（同一個 --work）。")
    os.environ["HF_HUB_OFFLINE"] = "1"
    if args.step in ("train", "train-full"):
        train(work, full=args.step == "train-full")
        return
    folder = {"adapter": "adapter", "full": "full"}.get(args.step)
    if folder and not (work / folder / "adapters.safetensors").is_file():
        parser.error(f"找不到 {folder}/，請先執行 {'train' if folder == 'adapter' else 'train-full'}（同一個 --work）。")
    test = exam30() if args.exam30 else rows["test"]
    evaluate(work, test, with_adapter=folder)


if __name__ == "__main__":
    main()
