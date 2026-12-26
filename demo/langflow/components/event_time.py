# 第 18 講第 ⑦ 步：Langflow 自訂元件「查活動時間」
# 用法：New Custom Component → Code → Ctrl+A 全刪 → 貼上本檔全部內容 → Check & Save
# 這個檔案是貼進 Langflow 用的，不能直接用 python 執行

from lfx.custom.custom_component.component import Component
from lfx.io import MessageTextInput, Output
from lfx.schema.message import Message

SOURCES = [  # 模擬：搜尋工具回傳的候選來源（同 demo/verified-answer/answer.py）
    {"id": "S1", "who": "市府公告", "official": True, "date": "11-01", "time": "上午十點"},
    {"id": "S2", "who": "社群貼文", "official": False, "date": "11-03", "time": "下午兩點"},
    {"id": "S3", "who": "市府更正", "official": True, "date": "11-05", "time": "下午三點"},
]


class EventTime(Component):
    display_name = "查活動時間"
    description = "查冬季市集活動幾點開始。只採用官方來源中日期最新的一筆，回傳時間與來源編號。"
    name = "EventTime"
    inputs = [MessageTextInput(name="event", display_name="活動名稱", tool_mode=True)]
    outputs = [Output(display_name="結果", name="result", method="lookup")]

    def lookup(self) -> Message:
        ok = [s for s in SOURCES if s["official"]]          # 只留官方
        if not ok:
            return Message(text="尚未查證：目前沒有官方來源")
        best = sorted(ok, key=lambda s: s["date"])[-1]      # 最新
        return Message(text=f"活動{best['time']}開始（{best['id']} {best['who']}）")
