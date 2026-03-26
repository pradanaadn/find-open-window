import ctypes
import time
from ctypes import wintypes
from typing import Optional, Generator

# --- Windows API Setup ---
user32 = ctypes.windll.user32

# Define the callback type: Returns BOOL, accepts (HWND, LPARAM)
WNDENUMPROC = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)

def get_window_titles() -> Generator[str, None, None]:
    """Helper to yield titles of all currently visible windows."""
    titles = []

    def callback(hwnd: int, l_param: int) -> bool:
        if user32.IsWindowVisible(hwnd):
            length = user32.GetWindowTextLengthW(hwnd)
            if length > 0:
                buffer = ctypes.create_unicode_buffer(length + 1)
                user32.GetWindowTextW(hwnd, buffer, length + 1)
                titles.append(buffer.value)
        return True

    # We wrap the callback to ensure it stays in memory during execution
    user32.EnumWindows(WNDENUMPROC(callback), 0)
    
    for title in titles:
        yield title

class WindowMonitor:
    def __init__(self, target_title: str, poll_interval: float = 1.0):
        self.target_title = target_title.lower()
        self.poll_interval = poll_interval

    def is_target_running(self) -> bool:
        """Checks if any visible window matches the target title."""
        for title in get_window_titles():
            print(f"Match found: {title}")

            if self.target_title in title.lower():
                return True
        return False

    def watch(self):
        """Infinite loop that triggers an action when the window is found."""
        print(f"Scanning for '{self.target_title}'...")
        
        try:
            while True:
                if self.is_target_running():
                    self.on_match_found()
                    break
                time.sleep(self.poll_interval)
        except KeyboardInterrupt:
            print("\nScanner stopped by user.")

    def on_match_found(self):
        """Place the logic you want to trigger here."""
        print("Action Triggered!")

# --- Execution ---
if __name__ == "__main__":
    monitor = WindowMonitor(target_title="Voice Call")
    monitor.watch()