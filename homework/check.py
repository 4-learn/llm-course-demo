"""對答案：python homework/check.py

先開假 ESP32（另一個終端機或 tmux）：
    python -m uvicorn --app-dir homework fake_esp32:app --port 8032
四個任務各給 ✓／✗。任務 1、2 不用連 ESP32；任務 3、4 要連。
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import camera as c  # noqa: E402


def run(name, cases, hint):
    for f, args, want in cases:
        try:
            got = f(*args)
        except Exception as e:  # 程式出錯也算沒過，但不中斷其他項
            got = type(e).__name__ + ": " + str(e)
        ok = want(got) if callable(want) else got == want
        if not ok:
            print("✗", name)
            print("    輸入", args, "→ 得到", repr(got))
            if not callable(want):
                print("    應該是", repr(want))
            print("    提示：", hint)
            return False
    print("✓", name)
    return True


def is_saved(msg):  # 回「拍好了：photos/…jpg（… bytes）」且檔案真的存在、是 JPEG
    if not isinstance(msg, str) or not msg.startswith("拍好了："):
        return False
    path = msg[len("拍好了："):].split("（")[0]
    return os.path.exists(path) and open(path, "rb").read(2) == b"\xff\xd8"


def is_fail(msg):
    return isinstance(msg, str) and msg.startswith("拍照失敗：")


try:
    import requests
    alive = requests.get(c.URL + "/capture", timeout=3).status_code in (200, 401, 422)
except Exception:
    alive = False

ok = [run("任務 1 聽懂要不要拍照（第 16、22 講）",
          [(c.want_photo, ("幫我拍一張",), True), (c.want_photo, ("看一下門口",), True),
           (c.want_photo, ("現在幾點？",), False), (c.pick_size, ("拍一張清楚的",), "large"),
           (c.pick_size, ("幫我拍一張",), "small")],
          "any(w in text for w in [...])；pick_size 找「大」「清楚」「高畫質」"),
      run("任務 2 只收白名單參數（第 19 講）",
          [(c.check_size, ("small",), (200, "small")), (c.check_size, ("large",), (200, "large")),
           (c.check_size, ("huge",), (422, "size 只能是 small 或 large")),
           (c.check_size, (1080,), (422, "size 只能是 small 或 large"))],
          "先 isinstance 檢查是字串，再看在不在 SIZES 裡")]
if not alive:
    print("✗ 任務 3、4：連不上 ESP32（" + c.URL + "）")
    print("    先開假 ESP32：python -m uvicorn --app-dir homework fake_esp32:app --port 8032")
    ok += [False, False]
else:
    ok.append(run("任務 3 呼叫 ESP32 拍照、存檔（第 4、19 講）",
                  [(c.take_photo, ("small",), is_saved), (c.take_photo, ("huge",), is_fail)],
                  "requests.get 帶 params 和 headers；r.content 寫成 .jpg；不合法的 size 不要送出去"))
    ok.append(run("任務 4 一句話 → 回覆（第 16、17、22 講）",
                  [(c.handle, ("幫我拍一張",), is_saved), (c.handle, ("現在幾點？",), "這個我還不會，請說「幫我拍一張」"),
                   (c.handle, ("　\t",), "請輸入指令")],
                  "先清理（split＋join），再判斷要不要拍，最後才呼叫 take_photo"))
print()
print("✓ 作業完成：四項都過了" if all(ok) else "✗ 還沒完成：照上面 ✗ 那一行修（" + str(sum(ok)) + "／4）")
