
import cv2
import mediapipe as mp
import math
import numpy as np


class HandController:

    def __init__(self):
        # MediaPipe 手部偵測
        self.mp_hands = mp.solutions.hands
        self.mp_drawing = mp.solutions.drawing_utils

        self.hands = self.mp_hands.Hands(
            static_image_mode=False,
            max_num_hands=1,
            min_detection_confidence=0.5,
            min_tracking_confidence=0.5
        )

        # 攝影機
        self.cap = None

        # 食指移動軌跡
        self.trajectory = []

        # 座標平滑
        self.smooth_x = None
        self.smooth_y = None
        self.SMOOTHING = 0.5

        # 手勢穩定判斷
        self.current_gesture = "OTHER"
        self.candidate_gesture = "OTHER"
        self.gesture_count = 0
        self.GESTURE_THRESHOLD = 3
        self.OTHER_COUNT = 0
        self.OTHER_LIMIT = 12
        self.previous_gesture = "OTHER"

    # 計算三個關節點形成的角度
    @staticmethod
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
    @classmethod
    def is_finger_extended(cls, hand_landmarks, mcp_id, pip_id, tip_id):
        landmarks = hand_landmarks.landmark

        angle = cls.calculate_angle(
            landmarks[mcp_id],
            landmarks[pip_id],
            landmarks[tip_id]
        )

        return angle > 150

    # 判斷是否只伸出食指
    @classmethod
    def is_pointing(cls, hand_landmarks):
        index = cls.is_finger_extended(hand_landmarks, 5, 6, 8)
        middle = cls.is_finger_extended(hand_landmarks, 9, 10, 12)
        ring = cls.is_finger_extended(hand_landmarks, 13, 14, 16)
        pinky = cls.is_finger_extended(hand_landmarks, 17, 18, 20)

        return index and not middle and not ring and not pinky

    # 判斷是否握拳
    @classmethod
    def is_fist(cls, hand_landmarks):
        middle = cls.is_finger_extended(hand_landmarks, 9, 10, 12)
        ring = cls.is_finger_extended(hand_landmarks, 13, 14, 16)
        pinky = cls.is_finger_extended(hand_landmarks, 17, 18, 20)

        return not middle and not ring and not pinky

    # 判斷軌跡是否接近圓形
    @staticmethod
    def is_circle(points):
        if len(points) < 30:
            return False

        points = np.array(points)

        center = np.mean(points, axis=0)

        distances = np.sqrt(
            np.sum((points - center) ** 2, axis=1)
        )

        average_radius = np.mean(distances)

        if average_radius < 20:
            return False

        variation = np.std(distances) / average_radius

        if variation > 0.35:
            return False

        start_distance = np.linalg.norm(points[0] - points[-1])

        if start_distance > average_radius * 0.8:
            return False

        angles = np.arctan2(
            points[:, 1] - center[1],
            points[:, 0] - center[0]
        )

        angle_diffs = np.diff(np.unwrap(angles))

        total_angle = abs(np.sum(angle_diffs))

        return total_angle > 5

    # 判斷軌跡屬於哪一種形狀
    @classmethod
    def recognize_shape(cls, points):
        if len(points) < 30:
            return "UNKNOWN"

        points = np.array(points, dtype=np.int32)

        contour = points.reshape((-1, 1, 2))

        perimeter = cv2.arcLength(contour, True)
        epsilon = 0.04 * perimeter

        approx = cv2.approxPolyDP(contour, epsilon, True)

        corners = len(approx)

        if corners == 3:
            return "TRIANGLE"

        elif corners == 4:
            return "SQUARE"

        elif cls.is_circle(points):
            return "CIRCLE"

        return "UNKNOWN"

    # 開啟攝影機
    def start_camera(self):
        if self.cap is None:
            self.cap = cv2.VideoCapture(0)

        return self.cap.isOpened()

    # 更新手部偵測
    def update(self):
        if self.cap is None or not self.cap.isOpened():
            return None

        ret, frame = self.cap.read()

        if not ret:
            return None

        # 鏡像翻轉
        frame = cv2.flip(frame, 1)

        # 轉換顏色並進行偵測
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = self.hands.process(rgb_frame)

        detected_shape = None

        # 偵測手部
        if results.multi_hand_landmarks:
            for hand_landmarks in results.multi_hand_landmarks:

                self.mp_drawing.draw_landmarks(
                    frame,
                    hand_landmarks,
                    self.mp_hands.HAND_CONNECTIONS
                )

                # 判斷目前手勢
                if self.is_pointing(hand_landmarks):
                    detected_gesture = "DRAWING"
                elif self.is_fist(hand_landmarks):
                    detected_gesture = "FIST"
                else:
                    detected_gesture = "OTHER"

                # 累積連續相同手勢的次數
                if detected_gesture == self.candidate_gesture:
                    self.gesture_count += 1
                else:
                    self.candidate_gesture = detected_gesture
                    self.gesture_count = 1

                # 短暫出現 OTHER 時，先保留原本手勢
                if detected_gesture == "OTHER":
                    self.OTHER_COUNT += 1

                    if self.OTHER_COUNT >= self.OTHER_LIMIT:
                        self.current_gesture = "OTHER"

                else:
                    self.OTHER_COUNT = 0

                    if self.gesture_count >= self.GESTURE_THRESHOLD:

                        self.previous_gesture = self.current_gesture
                        self.current_gesture = self.candidate_gesture

                        # 從 DRAWING 切換成 FIST 時判斷形狀
                        if (
                            self.previous_gesture == "DRAWING"
                            and self.current_gesture == "FIST"
                        ):
                            detected_shape = self.recognize_shape(
                                self.trajectory
                            )

                            self.trajectory.clear()

                # 取得食指指尖座標
                index_tip = hand_landmarks.landmark[8]

                h, w, _ = frame.shape

                raw_x = index_tip.x * w
                raw_y = index_tip.y * h

                # 初始化平滑座標
                if self.smooth_x is None:
                    self.smooth_x = raw_x
                    self.smooth_y = raw_y

                # 平滑座標
                self.smooth_x = (
                    self.smooth_x
                    + self.SMOOTHING * (raw_x - self.smooth_x)
                )

                self.smooth_y = (
                    self.smooth_y
                    + self.SMOOTHING * (raw_y - self.smooth_y)
                )

                x = int(self.smooth_x)
                y = int(self.smooth_y)
                cv2.circle(frame, (x, y), 12, (255, 0, 0), -1)

                # 只有 DRAWING 狀態才記錄軌跡
                if (
                    self.current_gesture == "DRAWING"
                    and detected_gesture == "DRAWING"
                ):
                    self.trajectory.append((x, y))

                    if len(self.trajectory) > 300:
                        self.trajectory.pop(0)

        else:
            # 沒有偵測到手時重設手勢
            self.current_gesture = "OTHER"
            self.previous_gesture = "OTHER"
            self.candidate_gesture = "OTHER"
            self.gesture_count = 0
            self.smooth_x = None
            self.smooth_y = None
        
        # 顯示目前手勢
        cv2.putText(
            frame,
            f"Gesture: {self.current_gesture}",
            (30, 50),
            cv2.FONT_HERSHEY_SIMPLEX,
            1,
            (0, 255, 0),
            2
        )

        # 繪製手指移動軌跡
        for i in range(1, len(self.trajectory)):
            x1, y1 = self.trajectory[i - 1]
            x2, y2 = self.trajectory[i]
            cv2.line(frame, (x1, y1), (x2, y2), (255, 0, 0), 3)

        cv2.imshow("Magic Paw - Hand Tracking", frame)
        cv2.waitKey(1)

        return detected_shape

    # 關閉攝影機
    def stop_camera(self):
        if self.cap is not None:
            self.cap.release()
            self.cap = None

        self.hands.close()
