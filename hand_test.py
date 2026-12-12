import cv2
import mediapipe as mp

import math

# 計算三個關節點形成的角度
def calculate_angle(a, b, c):
    ba = (a.x - b.x, a.y - b.y)
    bc = (c.x - b.x, c.y - b.y)

    dot = ba[0] * bc[0] + ba[1] * bc[1]
    mag_ba = math.hypot(*ba)
    mag_bc = math.hypot(*bc)

    if mag_ba == 0 or mag_bc == 0:
        return 0

    cosine = dot / (mag_ba * mag_bc)
    cosine = max(-1, min(1, cosine))

    return math.degrees(math.acos(cosine))


# 判斷手指是否伸直
def is_finger_extended(hand_landmarks, mcp_id, pip_id, tip_id):
    landmarks = hand_landmarks.landmark

    angle = calculate_angle(
        landmarks[mcp_id],
        landmarks[pip_id],
        landmarks[tip_id]
    )

    return angle > 150


# 判斷是否只伸出食指
def is_pointing(hand_landmarks):
    index = is_finger_extended(hand_landmarks, 5, 6, 8)
    middle = is_finger_extended(hand_landmarks, 9, 10, 12)
    ring = is_finger_extended(hand_landmarks, 13, 14, 16)
    pinky = is_finger_extended(hand_landmarks, 17, 18, 20)

    return index and not middle and not ring and not pinky


# 判斷是否握拳
def is_fist(hand_landmarks):
    middle = is_finger_extended(hand_landmarks, 9, 10, 12)
    ring = is_finger_extended(hand_landmarks, 13, 14, 16)
    pinky = is_finger_extended(hand_landmarks, 17, 18, 20)

    return not middle and not ring and not pinky

# 初始化 MediaPipe 手部偵測
mp_hands = mp.solutions.hands
mp_drawing = mp.solutions.drawing_utils

hands = mp_hands.Hands(
    static_image_mode=False,
    max_num_hands=1,
    min_detection_confidence=0.5,
    min_tracking_confidence=0.5
)

# 判斷軌跡是否接近圓形
def is_circle(points):
    if len(points) < 30:
        return False

    import numpy as np

    points = np.array(points)

    # 計算軌跡中心
    center = np.mean(points, axis=0)

    # 計算每個點到中心的距離
    distances = np.sqrt(
        np.sum((points - center) ** 2, axis=1)
    )

    average_radius = np.mean(distances)

    if average_radius < 20:
        return False

    # 檢查半徑是否穩定
    variation = np.std(distances) / average_radius

    if variation > 0.35:
        return False

    # 檢查起點和終點是否接近
    start_distance = np.linalg.norm(points[0] - points[-1])

    if start_distance > average_radius * 0.8:
        return False

    # 計算軌跡繞過的總角度
    angles = np.arctan2(
        points[:, 1] - center[1],
        points[:, 0] - center[0]
    )

    angle_diffs = np.diff(np.unwrap(angles))

    total_angle = abs(np.sum(angle_diffs))

    return total_angle > 5

# 判斷軌跡屬於哪一種形狀
def recognize_shape(points):
    import numpy as np

    if len(points) < 30:
        return "UNKNOWN"

    points = np.array(points, dtype=np.int32)

    # 將軌跡轉換成輪廓
    contour = points.reshape((-1, 1, 2))

    # 簡化輪廓
    perimeter = cv2.arcLength(contour, True)
    epsilon = 0.04 * perimeter

    approx = cv2.approxPolyDP(contour, epsilon, True)

    corners = len(approx)

    # 根據頂點數量判斷形狀
    if corners == 3:
        return "TRIANGLE"

    elif corners == 4:
        return "SQUARE"

    elif is_circle(points):
        return "CIRCLE"

    return "UNKNOWN"

# 開啟攝影機
cap = cv2.VideoCapture(0)

# 記錄食指移動軌跡
trajectory = []

# 食指座標平滑設定
smooth_x = None
smooth_y = None
SMOOTHING = 0.5

# 手勢穩定判斷
current_gesture = "OTHER"
candidate_gesture = "OTHER"
gesture_count = 0
GESTURE_THRESHOLD = 3
OTHER_COUNT = 0
OTHER_LIMIT = 12
previous_gesture = "OTHER"

while cap.isOpened():
    ret, frame = cap.read()

    if not ret:
        break

    # 鏡像翻轉
    frame = cv2.flip(frame, 1)

    # 轉換顏色，交給 MediaPipe 偵測
    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = hands.process(rgb_frame)

    # 偵測手部
    if results.multi_hand_landmarks:
        for hand_landmarks in results.multi_hand_landmarks:

            # 畫出手部骨架
            mp_drawing.draw_landmarks(
                frame,
                hand_landmarks,
                mp_hands.HAND_CONNECTIONS
            )
            # 判斷目前偵測到的手勢
            if is_pointing(hand_landmarks):
                detected_gesture = "DRAWING"
            elif is_fist(hand_landmarks):
                detected_gesture = "FIST"
            else:
                detected_gesture = "OTHER"

            # 累積連續相同手勢的次數
            if detected_gesture == candidate_gesture:
                gesture_count += 1
            else:
                candidate_gesture = detected_gesture
                gesture_count = 1

            # 短暫出現 OTHER 時，先保留原本手勢
            if detected_gesture == "OTHER":
                OTHER_COUNT += 1

                # OTHER 持續太久，才真正結束目前手勢
                if OTHER_COUNT >= OTHER_LIMIT:
                    current_gesture = "OTHER"

            else:
                OTHER_COUNT = 0

                # 達到門檻後才正式切換手勢
                if gesture_count >= GESTURE_THRESHOLD:

                    # 保存切換前的手勢
                    previous_gesture = current_gesture
 
                    # 更新目前手勢
                    current_gesture = candidate_gesture

                    # 如果從 DRAWING 切換成 FIST
                    if previous_gesture == "DRAWING" and current_gesture == "FIST":
                        print("成功進入繪圖結束判斷！")

                        shape = recognize_shape(trajectory)

                        if shape == "CIRCLE":
                            print("辨識結果：圓形！")
                        elif shape == "TRIANGLE":
                            print("辨識結果：三角形！")
                        elif shape == "SQUARE":
                            print("辨識結果：正方形！")
                        else:
                            print("無法辨識形狀")

                        trajectory.clear()


            # 取得食指指尖座標
            index_tip = hand_landmarks.landmark[8]

            # 將比例座標轉換成畫面座標
            h, w, _ = frame.shape

            # 取得原始食指座標
            raw_x = index_tip.x * w
            raw_y = index_tip.y * h

            # 第一次偵測時，初始化平滑座標
            if smooth_x is None:
                smooth_x = raw_x
                smooth_y = raw_y

            # 平滑座標，減少突然跳動
            smooth_x = smooth_x + SMOOTHING * (raw_x - smooth_x)
            smooth_y = smooth_y + SMOOTHING * (raw_y - smooth_y)

            # 轉換成整數座標
            x = int(smooth_x)
            y = int(smooth_y)

            # 只有在 DRAWING 狀態才記錄軌跡
            if current_gesture == "DRAWING" and detected_gesture == "DRAWING":
                trajectory.append((x, y))

                # 限制軌跡長度
                if len(trajectory) > 300:
                    trajectory.pop(0)

            # 用藍色圓點標記食指指尖
            cv2.circle(frame, (x, y), 12, (255, 0, 0), -1)

            # 顯示座標
            cv2.putText(
                frame,
                f"Index: ({x}, {y})",
                (x + 15, y - 15),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.6,
                (255, 0, 0),
                2
            )

    # 如果沒有偵測到手，重設手勢
    if not results.multi_hand_landmarks:
        current_gesture = "OTHER"
        previous_gesture = "OTHER"
        candidate_gesture = "OTHER"
        gesture_count = 0
        smooth_x = None
        smooth_y = None

    # 顯示目前手勢
    cv2.putText(
        frame,
        f"Gesture: {current_gesture}",
        (30, 50),
        cv2.FONT_HERSHEY_SIMPLEX,
        1,
        (0, 255, 0),
        2
    )

    # 設定軌跡連線的最大距離
    MAX_TRAJECTORY_DISTANCE = 1000

    # 畫出食指移動軌跡
    for i in range(1, len(trajectory)):
        x1, y1 = trajectory[i - 1]
        x2, y2 = trajectory[i]

        # 計算兩個座標之間的距離平方
        distance_squared = (x2 - x1) ** 2 + (y2 - y1) ** 2

        # 距離沒有超過限制才畫線
        if distance_squared <= MAX_TRAJECTORY_DISTANCE ** 2:
            cv2.line(
                frame,
                (x1, y1),
                (x2, y2),
                (255, 0, 0),
                3
            )

    # 顯示攝影機畫面
    cv2.imshow("Magic Paw - Hand Tracking", frame)

    # 按 Q 關閉
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
hands.close()
cv2.destroyAllWindows()
