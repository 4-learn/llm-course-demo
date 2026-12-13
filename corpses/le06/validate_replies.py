"""這具壞了：corpses/le06/validate_replies.py

只壞一個地方。修好後輸出要和
demo/vlm-json-check/validate_replies.py 一模一樣。

原本用途：用 pydantic 驗證 6 種模擬的 VLM 回覆，不合法的一律當 unknown。
規則：defect 三選一、confidence 0～100、evidence 不能是空字串。
不需要 .env。在 repo 根目錄執行：
    python corpses/le06/validate_replies.py
"""

from typing import Literal

from pydantic import BaseModel, Field, ValidationError


class VLMAnswer(BaseModel):
    defect: Literal["yes", "no", "unknown"]   # 只能三選一
    confidence: int = Field(ge=0, le=100)     # 0～100 的整數
    evidence: str                             # 根據


def to_label(raw):
    """VLM 回的文字 → (標籤, 原因)。不合法一律 unknown，不猜。"""
    try:
        answer = VLMAnswer.model_validate_json(raw)   # 文字 → 物件
    except ValidationError as e:
        return "unknown", e.errors()[0]["type"]       # 記下哪裡不合法
    return answer.defect, "ok"


# (編號, 模擬的 VLM 回覆)：正常 1 種＋各種不合法 5 種
replies = [
    ("R1", '{"defect": "yes", "confidence": 88, "evidence": "中央有裂紋"}'),
    ("R2", '看起來好像有一點刮痕'),
    ("R3", '{"defect": "maybe", "confidence": 60, "evidence": "不確定"}'),
    ("R4", '{"defect": "yes", "confidence": 150, "evidence": "很明顯"}'),
    ("R5", '{"defect": "yes", "confidence": 70, "evidence": ""}'),
    ("R6", '```json\n{"defect": "no", "confidence": 95, "evidence": "平整"}\n```'),
]

count = {}
for name, raw in replies:
    label, why = to_label(raw)                  # 驗證，不合法 → unknown
    count[label] = count.get(label, 0) + 1      # 數每種標籤幾個
    print(f"{name}  {label:8} {why}")
print("合計：", count)
