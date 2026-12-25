"""第 14 講考試：拿沒看過的題目考模型，數答對幾題。

改下面「設定」兩行，就能考不同的模型、不同的考卷。在 repo 根目錄執行：
    python demo/finetuning-lora/exam.py
"""
from peft import PeftModel

from _tools import answer, load_model, load_rows

# ---------- 設定 ----------
WHAT = "base"     # 考誰："base" 原模型（第 1 關）、"lora" 貼上修正貼（第 6 關）、"full" 全量微調（隱藏關）
EXAM30 = False    # False：原 6 題；True：30 題
# --------------------------

if WHAT == "full":
    model = load_model(".lora14/full")             # 全量微調後的整個模型
else:
    model = load_model()                           # 原模型
if WHAT == "lora":
    model = PeftModel.from_pretrained(model, ".lora14/adapter")   # 貼上修正貼

if EXAM30:
    test = load_rows("exam30")
else:
    test = load_rows("test")

ok = 0
for question, expected in test:
    got = answer(model, question)                  # 只給題目，答案留在程式裡對
    if got == expected:
        ok += 1
    print(f"{question.splitlines()[-1]}｜預期 {expected}｜輸出 {got}")
print(f"{WHAT}｜完全相符：{ok}/{len(test)}")
