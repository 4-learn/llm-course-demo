"""第 12 講（選做）：自己從 Hugging Face 下載一個資料集，查查看有沒有台灣專有名詞。

資料集：Heng666/Traditional_Chinese-aya_collection（aya_dataset 子集，apache-2.0，約 1 MB）
    繁體中文的「問題→回答」資料。不用登入就能下載。
第一次執行會下載到 ~/.cache/huggingface，之後就不用再下載。
在 repo 根目錄執行：
    python demo/rag-taiwan/peek_hf_dataset.py
"""
from datasets import load_dataset

# 跟模型一樣：用「發布者/名稱」下載；第二個參數是子集名稱
ds = load_dataset("Heng666/Traditional_Chinese-aya_collection",
                  "aya_dataset", split="train")
print("筆數：", len(ds))
print("欄位：", ds.column_names)
print("第 1 筆問題：", ds[0]["inputs"][:40])
print("第 1 筆回答：", ds[0]["targets"][:40])

for word in ["統聯", "普悠瑪", "騰雲座艙", "高鐵"]:
    n = sum(word in row["inputs"] + row["targets"] for row in ds)
    print(f"{word}：{n} 筆")
