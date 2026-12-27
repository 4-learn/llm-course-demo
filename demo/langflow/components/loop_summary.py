# 第 23 講：Langflow 自訂元件「匯整」（Loop 跑完後收結果）
# 用法：New Custom Component → Code → Ctrl+A 全刪 → 貼上本檔全部內容 → Check & Save
# 這個檔案是貼進 Langflow 用的，不能直接用 python 執行

from lfx.custom.custom_component.component import Component
from lfx.io import HandleInput, Output
from lfx.schema.message import Message


def by_index(row):  # 排序用：取出序號
    return row["index"]


class Summary(Component):
    display_name = "匯整"
    description = "把迴圈收回來的每一項排好，算成功幾項；失敗的那項也留著。"
    name = "Summary"
    inputs = [HandleInput(name="results", display_name="每項結果", input_types=["DataFrame", "Table"])]
    outputs = [Output(display_name="報告", name="report", method="report")]

    def report(self) -> Message:
        rows = self.results.to_dict(orient="records")
        rows.sort(key=by_index)                    # 照序號排好
        lines = [f"{r['index']}. {r['status']}：{r['answer']}" for r in rows]
        ok = sum(1 for r in rows if r["status"] == "ok")
        lines.append("")
        lines.append(f"成功 {ok}／處理 {len(rows)}，略過 {rows[0]['skipped'] if rows else 0}")
        return Message(text="\n".join(lines))
