import threading

import pywintypes
import win32file
import win32pipe


class PipeClient:
    """Client for a message-mode Windows named pipe."""

    def __init__(self, pipe_name: str):
        self._lock: threading.Lock = threading.Lock()
        try:
            self._handle: pywintypes.HANDLEType = win32file.CreateFile(
                pipe_name,
                win32file.GENERIC_READ | win32file.FILE_GENERIC_WRITE,
                0,
                None,
                win32file.OPEN_EXISTING,
                0,
                None,
            )
        except pywintypes.error as err:
            if err.args[0] == 2:
                print(f"No active pipe server named '{pipe_name}' is found.")
                print("Please start your server first.")


        res = win32pipe.SetNamedPipeHandleState(
            self._handle,
            win32pipe.PIPE_READMODE_MESSAGE,  # pyright: ignore[reportArgumentType]
            None,
            None,
        )
        if res:
            print(f"SetNamedPipeHandleState return code: {res}")

    def send(self, command: str) -> None:
        try:
            with self._lock:
                _ = win32file.WriteFile(self._handle, command.encode("utf-8"))
        except pywintypes.error as err:
            if err.args[0] == 2:
                print("No open pipe.")

    def close(self) -> None:
        win32file.CloseHandle(self._handle)
