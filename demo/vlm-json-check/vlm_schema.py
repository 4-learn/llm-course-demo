"""E06：VLM 回覆的規格（pydantic 模型）＋「不合法就當 unknown」的函式。

給 validate_replies.py、validate_live.py 匯入用，單獨執行不會印東西。
需要 pydantic（demo/defect-inspection/requirements.txt）。
"""

from typing import Literal

from pydantic import BaseModel, Field, ValidationError


class VLMAnswer(BaseModel):
    defect: Literal["yes", "no", "unknown"]   # 只能三選一
    confidence: int = Field(ge=0, le=100)     # 0～100 的整數
    evidence: str = Field(min_length=1)       # 根據，不能空


def to_label(raw):
    """VLM 回的文字 → (標籤, 原因)。不合法一律 unknown，不猜。"""
    try:
        # 文字 → 檢查 → 物件
        answer = VLMAnswer.model_validate_json(raw)
    except ValidationError as e:
        kind = e.errors()[0]["type"]   # 記下哪裡不合法
        return "unknown", kind
    return answer.defect, "ok"
