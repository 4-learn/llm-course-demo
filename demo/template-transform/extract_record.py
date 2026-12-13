"""請模型從一句話抽出資料物件（JSON），再用 validate_render 的規則檢查。

模型常把數字寫成文字、或自己編出不在允許值裡的狀態；
驗證沒過就不套模板。只送合成文字。需要 .env（見 README），在 repo 根目錄執行：
    python demo/template-transform/extract_record.py
"""
import contextlib
import io
import json
import os
import sys

from dotenv import load_dotenv
from openai import OpenAI

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
with contextlib.redirect_stdout(io.StringIO()):  # 照抄就好：import 時不印範例結果
    from validate_render import render, validate  # noqa: E402

load_dotenv(".env")
client = OpenAI(api_key=os.environ["LLM_API_KEY"],
                base_url=os.environ["LLM_BASE_URL"])
for text in ["林同學報名費一百八十元，還沒確認。",
             "王同學已經付清 250 元。"]:
    prompt = ("從句子抽出 JSON 物件，欄位 name、status（待確認／已付款／已取消）、"
              "amount（整數）。只回 JSON，不要其他文字。\n句子：" + text)
    r = client.chat.completions.create(
        model=os.environ["LLM_MODEL"],
        messages=[{"role": "user", "content": prompt}],
        max_completion_tokens=2048,
    )
    raw = (r.choices[0].message.content or "").strip()
    print("句子：", text)
    print("  模型回：", raw[:70])
    try:
        record = json.loads(raw)
    except json.JSONDecodeError:
        print("  ✗ 不是 JSON，不套模板")
        continue
    problem = validate(record)
    print("  ✗ 不套模板：" + problem if problem else "  ✓ " + render(record))
