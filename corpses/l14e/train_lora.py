"""這具壞了：corpses/l14e/train_lora.py（第 14 講第 6 關 workshop）

只壞一個地方。修好後重練、重考，要和 demo/finetuning-lora/train_lora.py 一樣 6/6、26/30。
跑之前先把 .lora14/adapter 改名備份（程式不覆蓋）；考試用 exam.py（WHAT = "lora"）。

原本用途：第 14 講第 5 關，訓練 LoRA 修正貼。

原模型凍結不動，只在旁邊貼上小小的修正貼，拿 24 筆範例練。
動手實驗：只改下面「設定」那幾行，重練、重考，看分數怎麼變。
在 repo 根目錄執行（4 核筆電約 5 分鐘）：
    python corpses/l14e/train_lora.py
"""
import torch
from peft import LoraConfig, get_peft_model

import sys
sys.path.insert(0, "demo/finetuning-lora")   # 借用 demo 的 _tools.py（照抄就好）
from _tools import (Picker, count_trainable, load_model_for_training, load_rows,
                    loss_of, save, set_seed, timer)

# ---------- 設定：做實驗只改這裡 ----------
STEPS = 120          # 練幾步：每一步看 3 題、改一次
LEARNING_RATE = 1e-4 # 學習率：每次改多少（0.0001，一次只改一點點）
SEED = 42            # 洗牌的亂數種子：換一個，結果會有一點不同
LORA = LoraConfig(
    r=8,                                   # 修正貼的寬度：越寬能學越多，檔案也越大
    lora_alpha=160,                        # 修正貼的音量：越大，模型越聽修正貼的（alpha ÷ r ＝ 20 倍）
    target_modules=["q_proj", "k_proj", "v_proj", "o_proj",   # 貼在哪幾張表：注意力 4 張
                    "gate_proj", "up_proj", "down_proj"],    #               消化 3 張
    layers_to_transform=[16, 17, 18, 19, 20, 21, 22, 23],     # 貼在哪幾層：24 層裡的最後 8 層
    lora_dropout=0.0,                      # 照抄就好：訓練時隨機關掉幾成修正貼、防背答案；這一講用 0
    task_type="CAUSAL_LM",                 # 照抄就好：「接話」的模型（看前面的字，猜下一個字）
)
# ------------------------------------------

set_seed(SEED)
model = load_model_for_training()          # 載入原模型
model = get_peft_model(model, LORA)        # 照 LORA 的設定：原模型凍結，貼上修正貼
count_trainable(model)

train = load_rows("train")                 # 24 筆練習題
valid = load_rows("valid")                 # 3 筆小考：看有沒有越練越好
picker = Picker(train)
trainable = [p for p in model.parameters() if p.requires_grad]
optimizer = torch.optim.Adam(trainable, lr=LEARNING_RATE)   # 改數字的人：只改修正貼，每次改多少看學習率（Adam 照抄就好）

start = timer()
for step in range(1, STEPS + 1):
    batch = picker.next(3)                 # ① 出題：拿 3 筆範例
    loss = loss_of(model, batch)           # ② 對答案：差多少（loss，越小越好）
    loss.backward()                        # ③ 檢討：每個數字該往大調還是往小調（照抄就好）
    optimizer.zero_grad()                  #    擦掉這次的檢討，下一步重算
    if step % 20 == 0 or step == 1:        # ④ 每 20 步小考一次
        with torch.no_grad():              #    小考只看分數，不學習
            val = loss_of(model, valid).item()
        print(f"第 {step} 步：練習 loss {loss.item():.3f}，小考 loss {val:.3f}，{timer() - start:.0f} 秒")

save(model, ".lora14/adapter")             # 只存修正貼
