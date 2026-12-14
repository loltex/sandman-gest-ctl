from contextlib import closing

from src.my_gesture_recognizer import MyGestureRecognizer
from src.my_hand_landmarker import MyHandLandmarker
from src.pipe_client import PipeClient
from src.webcam import stream_webcam

PIPE_NAME = r"\\.\pipe\Sandman"
GESTURE_RECOGNIZER_MODEL_PATH = "models/gesture_recognizer.task"
HAND_LANDMARKER_MODEL_PATH = "models/hand_landmarker.task"

GESTURE_COMMANDS = {
    "Pointing_Up": "playSound 2",
    "Thumb_Down": "playSound 0",
}


def main() -> None:
    try:
        with (
            closing(PipeClient(PIPE_NAME)) as pipe,
            closing(
                MyGestureRecognizer(
                    model_path=GESTURE_RECOGNIZER_MODEL_PATH,
                    gestures=GESTURE_COMMANDS,
                    on_gesture=lambda gesture: pipe.send(GESTURE_COMMANDS[gesture]),
                )
            ) as recognizer,
            closing(
                MyHandLandmarker(
                    model_path=HAND_LANDMARKER_MODEL_PATH
                )
            ) as detector
        ):
            stream_webcam(recognizer, detector)
    except AttributeError as err:
        print(f"Couldn't open a client pipe handle: {err}")


if __name__ == "__main__":
    main()
