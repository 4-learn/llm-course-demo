"""選修 E05 最小範例：用 pydantic 規定「回覆長什麼樣子」，不合規定就報錯。

不需要 .env，也不會連網。需要 pydantic（demo/defect-inspection/requirements.txt）。
在 repo 根目錄執行：
    python basics/be05_pydantic_model.py
"""

from typing import Literal

from pydantic import BaseModel, Field, ValidationError


# 1. 寫一張「表單」：每個欄位叫什麼、能填什麼
class Answer(BaseModel):
    defect: Literal["yes", "no", "unknown"]   # 只能三選一
    confidence: int = Field(ge=0, le=100)     # 整數，0 到 100


# 2. 合規定的 JSON 文字 → 變成物件，用 .欄位 取值
raw = '{"defect": "no", "confidence": 90}'
ok = Answer.model_validate_json(raw)
print("1.", ok.defect, ok.confidence)

# 3. 不合規定 → 丟出 ValidationError，用 try/except 接住
bad = ['{"defect": "maybe", "confidence": 90}',
       '{"defect": "no", "confidence": 150}', '不是 JSON']
for raw in bad:
    try:
        Answer.model_validate_json(raw)
        print("2. 通過", raw)
    except ValidationError as e:
        print("2. 擋下", e.errors()[0]["type"])  # 錯誤種類
