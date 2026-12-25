"""第 14 講的共用工具：照抄就好，不用看懂。

讀資料、把文字變成模型吃的數字、補齊長度、考試、存檔，都放在這裡，
讓 train_lora.py、exam.py 這些檔案只留下這一關要學的東西。
"""
import json
import os
import random
import time

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

os.environ["HF_HUB_OFFLINE"] = "1"      # 模型已經下載好，不再連網
DATA = "demo/finetuning-lora/data/"
MODEL = ".lora14/model"                  # download.py 下載的原模型
tokenizer = None


def check_model():
    if not os.path.isfile(MODEL + "/config.json"):
        print("找不到原模型，請先執行 python demo/finetuning-lora/download.py")
        raise SystemExit(1)


def load_rows(name):
    """讀一份 JSONL，回傳 [(題目, 答案), …]。"""
    rows = []
    with open(DATA + name + ".jsonl", encoding="utf-8") as f:
        for line in f:
            messages = json.loads(line)["messages"]
            rows.append((messages[0]["content"], messages[1]["content"]))
    return rows


def set_seed(seed):
    """固定亂數：修正貼的起始值、洗牌順序，每次都一樣。"""
    random.seed(seed)
    torch.manual_seed(seed)


def load_model(path=MODEL):
    """載入模型來考試（預設是原模型），順便載入把文字切成 token 的工具。"""
    global tokenizer
    check_model()
    tokenizer = AutoTokenizer.from_pretrained(MODEL)
    return AutoModelForCausalLM.from_pretrained(path)


def load_model_for_training():
    """載入原模型來訓練：用 float32，數字改得比較準。"""
    global tokenizer
    check_model()
    tokenizer = AutoTokenizer.from_pretrained(MODEL)
    return AutoModelForCausalLM.from_pretrained(MODEL, dtype=torch.float32)


def encode(question, answer):
    """一題變成數字；題目那段標成 -100：只對答案算 loss。"""
    prompt = tokenizer.apply_chat_template([{"role": "user", "content": question}],
                                           tokenize=False, add_generation_prompt=True)
    whole = tokenizer.apply_chat_template([{"role": "user", "content": question},
                                           {"role": "assistant", "content": answer}],
                                          tokenize=False)
    p = tokenizer(prompt)["input_ids"]
    ids = tokenizer(whole)["input_ids"]
    labels = [-100] * len(p) + ids[len(p):]
    return ids, labels


def make_batch(rows):
    """幾題湊成一批：長度不一樣，短的補到一樣長。"""
    pairs = [encode(q, a) for q, a in rows]
    size = max(len(ids) for ids, labels in pairs)
    all_ids, all_mask, all_labels = [], [], []
    for ids, labels in pairs:
        gap = size - len(ids)
        all_ids.append(ids + [tokenizer.pad_token_id] * gap)
        all_mask.append([1] * len(ids) + [0] * gap)
        all_labels.append(labels + [-100] * gap)
    return torch.tensor(all_ids), torch.tensor(all_mask), torch.tensor(all_labels)


def loss_of(model, rows):
    """這幾題，模型答得差多少（越小越好）。"""
    ids, mask, labels = make_batch(rows)
    return model(input_ids=ids, attention_mask=mask, labels=labels).loss


class Picker:
    """24 筆洗牌後輪流拿，每次拿 3 筆。"""
    def __init__(self, rows):
        self.rows = rows
        self.order = []

    def next(self, n):
        if len(self.order) < n:
            self.order += random.sample(range(len(self.rows)), len(self.rows))
        picked = []
        for _ in range(n):
            picked.append(self.rows[self.order.pop(0)])
        return picked


def count_trainable(model):
    """印出要訓練的數字有多少個。"""
    trainable = 0
    total = 0
    for p in model.parameters():
        total += p.numel()
        if p.requires_grad:
            trainable += p.numel()
    print(f"要訓練的數字：{trainable:,} 個（全部的 {100 * trainable / total:.3f}%）")


def answer(model, question):
    """請模型回答一題（溫度 0：每次一樣）。"""
    text = tokenizer.apply_chat_template([{"role": "user", "content": question}],
                                         tokenize=False, add_generation_prompt=True)
    inputs = tokenizer(text, return_tensors="pt")
    with torch.no_grad():
        out = model.generate(**inputs, max_new_tokens=16, do_sample=False)
    new = out[0][inputs["input_ids"].shape[1]:]
    return tokenizer.decode(new, skip_special_tokens=True).strip()


def save(model, folder):
    if os.path.exists(folder):
        print(f"{folder} 已經存在。請先改名備份，再重跑；程式不覆蓋。")
        raise SystemExit(1)
    model.save_pretrained(folder)
    tokenizer.save_pretrained(folder)
    size = 0
    for name in os.listdir(folder):
        if name.endswith(".safetensors"):
            size += os.path.getsize(folder + "/" + name)
    print(f"存到 {folder}：{size:,} bytes")


def timer():
    return time.time()
