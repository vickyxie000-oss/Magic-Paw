"""
Magic Paw - 攝影機測試程式 (camera_test.py)
用於測試電腦內建或外接攝影機是否能被 OpenCV 正常讀取。

操作方式：
- 執行後會彈出攝影機畫面視窗。
- 在視窗內按下鍵盤 [ Q ] 鍵或 [ ESC ] 鍵即可關閉測試並釋放攝影機。
"""

import sys
import cv2


def test_camera():
    print("==================================================")
    print("       Magic Paw - 攝影機連線測試工具")
    print("==================================================")
    print("[資訊] 正在嘗試開啟預設攝影機 (Index 0)...")

    # 1. 使用 cv2.VideoCapture(0) 開啟預設攝影機
    cap = cv2.VideoCapture(0)

    # 2. 如果無法開啟，顯示清楚的錯誤提示
    if not cap.isOpened():
        print("\n--------------------------------------------------")
        print("【錯誤】無法開啟預設攝影機 (Index 0)！")
        print("可能的原因與排查建議：")
        print("1. 隱私權權限：請確認 Windows「設定」->「隱私權與安全性」->「相機」中，")
        print("   已開啟「允許應用程式存取您的相機」以及「允許傳統型應用程式存取相機」。")
        print("2. 鏡頭被占用：請確認目前沒有其他軟體正在使用攝影機（如 Zoom、Teams、Line、瀏覽器或相機 App）。")
        print("3. 硬體開關：部分筆記型電腦鍵盤上有實體視訊開關快捷鍵（如 Fn + F6/F10），或鏡頭上方有實體防窺撥片。")
        print("4. 設備代號：若您使用的是外接 USB 鏡頭，索引可能不是 0（可嘗試調整為 1 或 2）。")
        print("--------------------------------------------------\n")
        sys.exit(1)

    print("[成功] 攝影機已成功開啟！")
    print("[提示] 請點選攝影機視窗，按下鍵盤 [ Q ] 鍵即可結束測試。\n")

    window_name = "Magic Paw - Camera Test (Press Q to Exit)"
    cv2.namedWindow(window_name, cv2.WINDOW_AUTOSIZE)

    # 3. 持續讀取並顯示攝影機畫面
    try:
        while True:
            ret, frame = cap.read()
            frame = cv2.flip(frame, 1)
            if not ret or frame is None:
                print("【警告】無法持續讀取攝影機畫面幀，可能連線中斷。")
                break

            # 在畫面上印出操作指引文字
            cv2.putText(
                frame,
                "Press 'Q' to Exit",
                (20, 40),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.8,
                (0, 255, 0),
                2,
                cv2.LINE_AA,
            )

            cv2.imshow(window_name, frame)

            # 4. 按下 Q 或 q 鍵關閉視窗（同時支援 ESC）
            key = cv2.waitKey(1) & 0xFF
            if key in (ord("q"), ord("Q"), 27):
                print("[資訊] 已接收到退出鍵指令。")
                break

    except KeyboardInterrupt:
        print("\n[資訊] 接收到中斷訊號。")
    finally:
        # 確保釋放攝影機與關閉視窗
        cap.release()
        cv2.destroyAllWindows()
        print("[資訊] 攝影機已釋放，視窗已關閉，測試結束。")


if __name__ == "__main__":
    test_camera()
