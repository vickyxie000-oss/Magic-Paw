import cv2
from hand_controller import HandController

# 建立手勢控制器
controller = HandController()

# 開啟攝影機
if not controller.start_camera():
    print("攝影機開啟失敗！")
    exit()

print("攝影機已開啟！")
print("請伸出食指畫圖，畫完後握拳。")
print("按 Q 可以結束測試。")

try:
    while True:
        frame, detected_shape = controller.update()

        if frame is None:
            continue

        if detected_shape:
            print("辨識結果：", detected_shape)

        cv2.imshow("Magic Paw Hand Test", frame)

        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

finally:
    controller.stop_camera()
    cv2.destroyAllWindows()