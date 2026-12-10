import time
import threading

import cv2
import mediapipe as mp

import pywintypes
import win32file
import win32pipe

BaseOptions = mp.tasks.BaseOptions
GestureRecognizer = mp.tasks.vision.GestureRecognizer
GestureRecognizerOptions = mp.tasks.vision.GestureRecognizerOptions
VisionRunningMode = mp.tasks.vision.RunningMode

last_gesture = None
pipe_lock = threading.Lock()

handle = win32file.CreateFile(
    r"\\.\pipe\Sandman",
    win32file.GENERIC_READ | win32file.FILE_GENERIC_WRITE,
    0,
    None,
    win32file.OPEN_EXISTING,
    0,
    None
)

res = win32pipe.SetNamedPipeHandleState(handle, win32pipe.PIPE_READMODE_MESSAGE, None, None)  # pyright: ignore[reportArgumentType]
if res:
    print(f"SetNamedPipeHandleState return code: {res}")

def gesture_recognizer_on_result(result, output_image: mp.Image, timestamp_ms: int):  # pyright: ignore[reportMissingParameterType]
    global last_gesture

    if result.gestures:
        shown_gesture = result.gestures[0][0].category_name

        if shown_gesture not in ("Pointing_Up", "Thumb_Down"):
            last_gesture = None
            return

        if last_gesture == shown_gesture:
            return

        last_gesture = shown_gesture
        print(last_gesture, shown_gesture)

        if shown_gesture == "Pointing_Up":
            try:
                with pipe_lock:
                   _ = win32file.WriteFile(handle, "playSound 2".encode("utf-8"))
            except pywintypes.error as err:
                if err.args[0] == 2:
                    print("No open pipe.")
        elif shown_gesture == "Thumb_Down":
            try:
                with pipe_lock:
                    _ = win32file.WriteFile(handle, "playSound 0".encode("utf-8"))
            except pywintypes.error as err:
                if err.args[0] == 2:
                    print("No open pipe.")


gesture_options = GestureRecognizerOptions(
    base_options=BaseOptions(model_asset_path="models/gesture_recognizer.task"),
    running_mode=VisionRunningMode.LIVE_STREAM,
    num_hands=2,
    result_callback=gesture_recognizer_on_result,
)

gesture_recognizer = GestureRecognizer.create_from_options(gesture_options)


def stream_webcam(gesture_recognizer, camera_index: int = 0):  # pyright: ignore[reportMissingParameterType]
    cap = cv2.VideoCapture(camera_index)

    try:
        while cap.isOpened():
            ok, bgr_frame = cap.read()
            if not ok:
                break

            rgb_frame = cv2.cvtColor(bgr_frame, cv2.COLOR_BGR2RGB)

            mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb_frame)
            timestamp_ms = time.monotonic_ns() // 1_000_000

            # Async: automatically drops incoming camera frames when busy so results stay current
            # Gestures at 795016584 ms: [[Category(index=-1, score=0.646267294883728, display_name=None, category_name='Open_Palm')]]
            gesture_recognizer.recognize_async(mp_image, timestamp_ms)
    finally:
        cap.release()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    stream_webcam(gesture_recognizer)
