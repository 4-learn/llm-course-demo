"""第 14 講隱藏關：全量微調——不貼修正貼，直接改整個模型。

和 train_lora.py 只差一個地方：沒有 LoRA，原模型的數字全部都改
（詞嵌入表除外）。記憶體約 7 GB，8 GB 的筆電可能跑不動。在 repo 根目錄執行：
    python demo/finetuning-lora/train_full.py
"""
import torch

from _tools import (Picker, count_trainable, load_model_for_training, load_rows,
                    loss_of, save, set_seed, timer)

# ---------- 設定：和 train_lora.py 一樣 ----------
STEPS = 120
LEARNING_RATE = 1e-4
SEED = 42
# ------------------------------------------------

set_seed(SEED)
model = load_model_for_training()           # 載入原模型

# ↓↓↓ 和 train_lora.py 唯一不同的地方 ↓↓↓
# train_lora.py：get_peft_model(model, LORA) → 原模型凍結，只練修正貼
# train_full.py：不貼修正貼，原模型的數字「全部」拿來練 ← 這就是全量微調
for p in model.parameters():
    p.requires_grad = True                  # requires_grad = True：這個數字要練
model.get_input_embeddings().weight.requires_grad = False   # 只有詞嵌入表不動
# ↑↑↑
count_trainable(model)                      # 會印出 72.444%（LoRA 是 0.296%）

train = load_rows("train")
valid = load_rows("valid")
picker = Picker(train)
trainable = [p for p in model.parameters() if p.requires_grad]
optimizer = torch.optim.Adam(trainable, lr=LEARNING_RATE)

start = timer()
for step in range(1, STEPS + 1):
    batch = picker.next(3)                 # ① 出題
    loss = loss_of(model, batch)           # ② 對答案
    loss.backward()                        # ③ 檢討：每個數字該往大調還是往小調（照抄就好）
    optimizer.step()                       #    照檢討改一點點
    optimizer.zero_grad()                  #    擦掉這次的檢討，下一步重算
    if step % 20 == 0 or step == 1:        # ④ 小考
        with torch.no_grad():              #    小考只看分數，不學習
            val = loss_of(model, valid).item()
        print(f"第 {step} 步：練習 loss {loss.item():.3f}，小考 loss {val:.3f}，{timer() - start:.0f} 秒")

save(model, ".lora14/full")                # 存整個模型（約 2 GB）
