"""
Infinity AI — PC Controller
Controls applications, mouse, keyboard, and system commands.
"""

import os
import subprocess
import datetime


class PCController:
    """Controls PC operations: open/close apps, mouse, keyboard, system."""

    # Common Windows applications
    APPS = {
        "chrome": ["start chrome", "chrome.exe"],
        "google chrome": ["start chrome", "chrome.exe"],
        "firefox": ["start firefox", "firefox.exe"],
        "notepad": ["notepad.exe"],
        "calculator": ["calc.exe"],
        "calc": ["calc.exe"],
        "explorer": ["explorer.exe"],
        "file explorer": ["explorer.exe"],
        "vscode": ["code"],
        "visual studio code": ["code"],
        "word": ["start winword"],
        "excel": ["start excel"],
        "powerpoint": ["start powerpnt"],
        "task manager": ["taskmgr.exe"],
        "cmd": ["cmd.exe"],
        "command prompt": ["cmd.exe"],
        "terminal": ["wt.exe", "cmd.exe"],
        "paint": ["mspaint.exe"],
        "settings": ["start ms-settings:"],
        "spotify": ["start spotify:"],
        "telegram": ["start telegram"],
        "discord": ["start discord"],
        "brave": ["start brave"],
        "edge": ["start msedge"],
        "microsoft edge": ["start msedge"],
    }

    def open_app(self, app_name: str) -> str:
        """Open an application by name."""
        app_lower = app_name.lower().strip()

        # Check known apps
        for key, executables in self.APPS.items():
            if key in app_lower or app_lower in key:
                for exe in executables:
                    try:
                        subprocess.Popen(exe, shell=True)
                        return f"✅ Opening {app_name}..."
                    except Exception:
                        continue

        # Try direct execution
        try:
            subprocess.Popen(app_name, shell=True)
            return f"✅ Trying to open '{app_name}'..."
        except Exception as e:
            return f"❌ Could not open '{app_name}': {e}"

    def close_app(self, app_name: str) -> str:
        """Close an application by name."""
        app_lower = app_name.lower().strip()
        try:
            # Try with .exe extension
            exe_name = app_lower if app_lower.endswith(".exe") else f"{app_lower}.exe"
            result = subprocess.run(
                f"taskkill /f /im {exe_name}",
                shell=True, capture_output=True, text=True
            )
            if result.returncode == 0:
                return f"✅ Closed {app_name}."
            else:
                # Try by window title
                subprocess.run(
                    f'taskkill /f /fi "WINDOWTITLE eq {app_name}"',
                    shell=True, capture_output=True
                )
                return f"✅ Attempted to close {app_name}."
        except Exception as e:
            return f"❌ Error closing {app_name}: {e}"

    def take_screenshot(self) -> str:
        """Take a screenshot and save to Desktop."""
        try:
            import pyautogui
            ts = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
            path = os.path.expanduser(f"~/Desktop/screenshot_{ts}.png")
            screenshot = pyautogui.screenshot()
            screenshot.save(path)
            return f"✅ Screenshot saved: {path}"
        except ImportError:
            return "❌ pyautogui not installed. Run: pip install pyautogui"
        except Exception as e:
            return f"❌ Screenshot failed: {e}"

    def type_text(self, text: str) -> str:
        """Type text using keyboard automation."""
        try:
            import pyautogui
            import time
            time.sleep(0.5)  # Brief delay for user to focus window
            pyautogui.typewrite(text, interval=0.02) if text.isascii() else pyautogui.write(text)
            return f"✅ Typed: '{text[:50]}{'...' if len(text) > 50 else ''}'"
        except ImportError:
            return "❌ pyautogui not installed."
        except Exception as e:
            return f"❌ Type error: {e}"

    def move_mouse(self, command: str) -> str:
        """Move mouse based on natural language command."""
        try:
            import pyautogui
            screen_w, screen_h = pyautogui.size()

            cmd = command.lower()
            if "center" in cmd or "মাঝে" in cmd:
                pyautogui.moveTo(screen_w // 2, screen_h // 2, duration=0.3)
            elif "top-right" in cmd or "উপরে ডানে" in cmd:
                pyautogui.moveTo(screen_w - 10, 10, duration=0.3)
            elif "top-left" in cmd or "উপরে বামে" in cmd:
                pyautogui.moveTo(10, 10, duration=0.3)
            elif "bottom-right" in cmd or "নিচে ডানে" in cmd:
                pyautogui.moveTo(screen_w - 10, screen_h - 10, duration=0.3)
            elif "bottom-left" in cmd or "নিচে বামে" in cmd:
                pyautogui.moveTo(10, screen_h - 10, duration=0.3)
            else:
                return "❌ Specify position: center, top-right, top-left, bottom-right, bottom-left"

            return f"✅ Mouse moved."
        except ImportError:
            return "❌ pyautogui not installed."
        except Exception as e:
            return f"❌ Mouse error: {e}"

    def list_desktop(self) -> str:
        """List items on Desktop."""
        desktop = os.path.expanduser("~/Desktop")
        try:
            items = os.listdir(desktop)
            if not items:
                return "Desktop is empty."
            return "Desktop items:\n" + "\n".join(f"  • {i}" for i in items[:30])
        except Exception as e:
            return f"❌ Error: {e}"

    def shutdown(self) -> str:
        """Schedule system shutdown."""
        try:
            subprocess.run("shutdown /s /t 60", shell=True)
            return "⚠️ Computer will shut down in 60 seconds. Run 'shutdown /a' to cancel."
        except Exception as e:
            return f"❌ Shutdown error: {e}"

    def restart(self) -> str:
        """Schedule system restart."""
        try:
            subprocess.run("shutdown /r /t 60", shell=True)
            return "⚠️ Computer will restart in 60 seconds. Run 'shutdown /a' to cancel."
        except Exception as e:
            return f"❌ Restart error: {e}"

    def lock_screen(self) -> str:
        """Lock the screen."""
        try:
            subprocess.run("rundll32.exe user32.dll,LockWorkStation", shell=True)
            return "✅ Screen locked."
        except Exception as e:
            return f"❌ Lock error: {e}"
