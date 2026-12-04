import time
import pyautogui


class KeyboardController:

    def __init__(self, cooldown=1.0, hold_time=0.7):

        self.cooldown = cooldown
        self.hold_time = hold_time

        self.last_execution = float("-inf")

        self.active_command = None
        self.gesture_start = None
        self.executed = False

        # Available keyboard commands
        self.commands = {

            "COPY": ("ctrl", "c"),

            "PASTE": ("ctrl", "v"),

            "UNDO": ("ctrl", "z"),

            "SWITCH_WINDOW": ("alt", "tab")

        }

    def execute(self, command):

        current_time = time.monotonic()

        # Ignore unsupported commands
        if command not in self.commands:

            self.reset()

            return False

        # Detect a new gesture
        if command != self.active_command:

            self.active_command = command
            self.gesture_start = current_time
            self.executed = False

            return False

        # Check how long the gesture has been held
        elapsed = current_time - self.gesture_start

        if elapsed < self.hold_time:

            return False

        # Prevent repeated execution
        if self.executed:

            return False

        # Check cooldown
        if current_time - self.last_execution < self.cooldown:

            return False

        # Get the keyboard keys
        keys = self.commands[command]

        # Execute keyboard shortcut
        pyautogui.hotkey(*keys)

        self.last_execution = current_time
        self.executed = True

        print(f"Command executed: {command}")

        return True

    def reset(self):

        self.active_command = None
        self.gesture_start = None
        self.executed = False