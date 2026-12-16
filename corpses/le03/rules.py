"""【壞掉的版本】選修 E03：告警第一步處置的「程式關卡」——白名單、格式檢查、退回保底。

模型只負責「寫通知＋建議一個動作」；能不能用，由這裡的程式決定。
這裡的動作都只是「建議」，程式不會去執行（執行與人員確認是 E17 的事）。
被 check_replies.py、first_step.py import 使用；只用標準函式庫。
"""

import json

ALLOWED = {                       # 白名單：第一步只能從這 4 個挑
    "notify_oncall": "通知值班人員",
    "recheck_image": "重拍複檢",
    "hold_batch": "暫扣這一批待複檢",
    "check_camera": "檢查鏡頭",
}
FALLBACK = "notify_oncall"        # 保底：不合格一律退回通知值班人員
MAX_LEN = 60                      # 通知最多 60 個字
NEED = {"alert_id": str, "camera": str, "kind": str,   # 告警必備欄位
        "conf": float, "count": int}


def check_alert(alert):
    """告警進來先檢查；回傳 None＝合格，否則回傳原因。"""
    for key, kind in NEED.items():
        if key not in alert:
            return f"告警少了 {key}"
        if not isinstance(alert[key], kind):
            return f"告警的 {key} 不是 {kind.__name__}"
    return None


def check_reply(text, alert):
    """檢查模型回覆；合格回 (dict, None)，不合格回 (None, 原因)。"""
    try:
        reply = json.loads(text)                 # 第 1 關：是 JSON 嗎
    except json.JSONDecodeError:
        return None, "不是 JSON"
    if not isinstance(reply, dict):
        return None, "不是 {…} 物件"
    message = reply.get("message")               # 第 2 關：通知
    if not isinstance(message, str) or not message.strip():
        return None, "沒有 message"
    if len(message) > MAX_LEN:
        return None, f"message 超過 {MAX_LEN} 字"
    if alert["camera"] not in message:           # 要寫出哪一台
        return None, "message 沒寫相機編號"
    action = reply.get("action")                 # 第 3 關：白名單
    if not any(action in name for name in ALLOWED):
        return None, f"{action!r} 不在白名單"
    return {"message": message, "action": action}, None


def fallback(alert, why):
    """保底：程式自己用模板寫通知，動作固定 notify_oncall。"""
    camera = alert.get("camera", "?")
    kind = alert.get("kind", "?")
    return {"message": f"{camera} {kind} 告警，請值班人員確認",
            "action": FALLBACK, "fallback": why}
