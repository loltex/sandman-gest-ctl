import time

import cv2

from src.my_gesture_recognizer import MyGestureRecognizer
from src.my_hand_landmarker import MyHandLandmarker

# Whether to stream the webcam
FLAG_SHOW_CAM = 1
# Whether to draw the connections
FLAG_DRAW_CONNECTIONS = 1


def stream_webcam(
    gesture_recognizer: MyGestureRecognizer,
    hand_landmarker: MyHandLandmarker,
    camera_index: int = 0,
) -> None:
    cap = cv2.VideoCapture(camera_index)

    try:
        while cap.isOpened():
            ok, bgr_frame = cap.read()
            if not ok:
                break

            rgb_frame = cv2.cvtColor(bgr_frame, cv2.COLOR_BGR2RGB)
            timestamp_ms = time.monotonic_ns() // 1_000_000
            gesture_recognizer.recognize_async(rgb_frame, timestamp_ms)

            if FLAG_SHOW_CAM:
                display_image = bgr_frame

                if FLAG_DRAW_CONNECTIONS:
                    hand_landmarker.detect_async(rgb_frame, timestamp_ms)
                    detection_result = hand_landmarker.latest_result
                    if detection_result is not None:
                        display_image = hand_landmarker.draw_landmarks_on_image(
                            bgr_frame, detection_result
                        )
                cv2.imshow("Webcam", display_image)

            if cv2.waitKey(1) & 0xFF == ord("q"):
                break
    finally:
        cap.release()
        cv2.destroyAllWindows()
