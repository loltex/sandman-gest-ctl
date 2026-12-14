from collections.abc import Callable, Collection

import mediapipe as mp

BaseOptions = mp.tasks.BaseOptions
GestureRecognizer = mp.tasks.vision.GestureRecognizer
GestureRecognizerOptions = mp.tasks.vision.GestureRecognizerOptions
VisionRunningMode = mp.tasks.vision.RunningMode


class MyGestureRecognizer:
    """Calls `on_gesture` once each time one of `gestures` starts being shown."""

    def __init__(
        self,
        model_path: str,
        gestures: Collection[str],
        on_gesture: Callable[[str], None],
    ):
        self._gestures: Collection[str] = gestures
        self._on_gesture: Callable[[str], None] = on_gesture
        self._last_gesture: str | None = None

        options = GestureRecognizerOptions(
            base_options=BaseOptions(model_asset_path=model_path),
            running_mode=VisionRunningMode.LIVE_STREAM,
            num_hands=2,
            result_callback=self._on_result,
        )
        self._recognizer = GestureRecognizer.create_from_options(options)  # pyright: ignore[reportUnannotatedClassAttribute]

    def recognize_async(self, rgb_frame, timestamp_ms: int) -> None:  # pyright: ignore[reportMissingParameterType]
        # Async: automatically drops incoming camera frames when busy so results stay current
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb_frame)
        self._recognizer.recognize_async(mp_image, timestamp_ms)

    def close(self) -> None:
        self._recognizer.close()

    # Runs on a MediaPipe thread. Example of result.gestures:
    # [[Category(index=-1, score=0.646267294883728, display_name=None, category_name='Open_Palm')]]
    def _on_result(self, result, _output_image: mp.Image, _timestamp_ms: int) -> None:  # pyright: ignore[reportMissingParameterType]
        if not result.gestures:
            return

        shown_gesture = result.gestures[0][0].category_name

        if shown_gesture not in self._gestures:
            self._last_gesture = None
            return

        if shown_gesture == self._last_gesture:
            return

        self._last_gesture = shown_gesture
        print(shown_gesture)
        self._on_gesture(shown_gesture)
