"""選修 E07：測試圖清單＋正確答案（給 run_yolo.py、run_vlm.py 匯入，單獨執行會印清單）。

答案從 YOLO 標註檔來：images/test/x.png 對到 labels/test/x.txt，
標註檔有內容＝有瑕疵（yes），空的＝正常（no）。影像課的 MSDD、
repo 內附的合成刮痕圖都是這種排法，所以兩個模型用的是「同一份答案」。
環境變數 TEST_IMAGES 指向 images/test 資料夾；沒設就用 repo 內附的合成圖（模擬）。
在 repo 根目錄執行：
    python demo/model-compare/testset.py
"""

import os
from pathlib import Path

DEFAULT = "demo/defect-inspection/yolo_data/images/test"   # 合成刮痕圖（模擬）


def test_images():
    """回傳 [(圖片路徑, 答案), ...]，依檔名排好。"""
    folder = Path(os.environ.get("TEST_IMAGES", DEFAULT))
    items = []
    for path in sorted(folder.glob("*")):
        if path.suffix.lower() not in (".png", ".jpg", ".jpeg"):
            continue                                       # 不是圖片就跳過
        label = folder.parent.parent / "labels" / folder.name / (path.stem + ".txt")
        truth = "yes" if label.read_text().strip() else "no"   # 有框＝有瑕疵
        items.append((path, truth))
    return items


if __name__ == "__main__":
    items = test_images()
    print(len(items), "張；yes", sum(t == "yes" for _, t in items), "張")
    for path, truth in items[:3]:
        print(path.name, truth)
