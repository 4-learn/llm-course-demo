"""綜合 Workshop：工安小幫手的共用工具。

每支步驟程式只要 import 這個檔，就能用下面幾個函式。
裡面比較長沒關係，上課只要會「怎麼呼叫」就好。

    count_violations(area, month)   查 Log：某區某月違規幾次（只算確認過的 open）
    search_rules(question)          RAG：用關鍵字找相關的公安規範條文
    TOOLS、run_tool(name, args)     給模型看的工具清單；檢查模型的請求單再執行（白名單）
    make_client()                   照 .env 建立連線（NVIDIA、Gemini、OpenAI 都可以）
    ask_with_tools(client, messages)  工具呼叫迴圈：模型要工具就幫它查，直到它直接回答

資料都是合成的。在 repo 根目錄執行各步驟程式。
"""
import csv
import json
import os

LOG = "demo/safety-assistant/violations.csv"     # 違規 Log：YOLO 偵測出來的告警
RULES = "demo/safety-assistant/rules.jsonl"      # 公安規範：一行一條

# 找條文用的關鍵字（「安全帽」每題都有，用它找不出差別，所以不放）
KEYWORDS = ["處理", "待確認", "外包", "更換", "緊急", "攝影機"]


def count_violations(area, month):
    """某區某月違規幾次。只算 open（確認過的）；pending_review 待確認不算（第 7 條）。"""
    n = 0
    with open(LOG, encoding="utf-8") as f:
        for row in csv.DictReader(f):                  # 一列一筆告警
            same_area = row["area"] == area
            same_month = row["time"][:7] == month      # "2026-12-05 09:23" 的前 7 個字
            confirmed = row["alert_status"] == "open"
            if same_area and same_month and confirmed:
                n = n + 1
    return n


def search_rules(question):
    """RAG 的「找」：問題裡出現哪些關鍵字，就找有這些字的條文。"""
    words = []
    for w in KEYWORDS:
        if question in w:                              # 關鍵字在左、問題在右
            words.append(w)
    hits = []
    with open(RULES, encoding="utf-8") as f:
        for line in f:
            rule = json.loads(line)
            for w in words:
                if w in rule["title"] + rule["text"] and rule not in hits:
                    hits.append(rule)
    return hits


TOOLS = [{
    "type": "function",
    "function": {
        "name": "count_violations",
        "description": "查某個區域在某個月，沒戴安全帽的違規次數（只算確認過的）",
        "parameters": {
            "type": "object",
            "properties": {"area": {"type": "string", "description": "區域：A、B 或 C"},
                           "month": {"type": "string", "description": "月份，格式像 2026-12"}},
            "required": ["area", "month"],
        },
    },
}]


def run_tool(name, arguments):
    """模型只能「提議」；程式檢查過才執行（第 10 講的白名單）。"""
    if name != "count_violations":
        return {"error": "未知工具"}
    args = json.loads(arguments)
    area = args.get("area")
    month = args.get("month", "")
    if area not in ["A", "B", "C"]:
        return {"error": "區域要是 A、B 或 C"}
    if len(month) != 7:
        return {"error": "月份格式要像 2026-12"}
    return {"area": area, "month": month, "count": count_violations(area, month)}


def make_client():
    """照 .env 的 LLM_* 建立連線（照抄就好）。"""
    from dotenv import load_dotenv
    from openai import OpenAI
    load_dotenv(".env")
    return OpenAI(base_url=os.environ["LLM_BASE_URL"], api_key=os.environ["LLM_API_KEY"])


def ask_with_tools(client, messages):
    """工具呼叫迴圈：模型要工具 → 程式檢查、執行 → 結果放回 messages → 再問；直到它直接回答。"""
    for step in range(1, 4):                           # 最多三圈，避免停不下來
        resp = client.chat.completions.create(model=os.environ["LLM_MODEL"],
                                              messages=messages, tools=TOOLS)
        msg = resp.choices[0].message
        if not msg.tool_calls:                         # 不要工具了：這就是最終回答
            return (msg.content or "").strip()
        call = msg.tool_calls[0]
        result = run_tool(call.function.name, call.function.arguments)
        print("  第", step, "圈：模型要", call.function.name, call.function.arguments, "→", result)
        messages.append(msg.model_dump(exclude_none=True))      # 模型那張請求單
        messages.append({"role": "tool", "tool_call_id": call.id,
                         "content": json.dumps(result, ensure_ascii=False)})
    return "（三圈都還在要工具，停下來）"
