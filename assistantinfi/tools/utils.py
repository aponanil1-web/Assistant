"""
Infinity AI — Utility Classes
File management, self-upgrade, and helper functions.
"""

import os
import sys
import shutil
import subprocess


class FileManager:
    """Manages file operations: copy, move, delete, create."""

    def copy_file(self, src: str, dst: str) -> str:
        try:
            src = os.path.expanduser(src)
            dst = os.path.expanduser(dst)
            shutil.copy2(src, dst)
            return f"✅ Copied: {src} → {dst}"
        except Exception as e:
            return f"❌ Copy failed: {e}"

    def move_file(self, src: str, dst: str) -> str:
        try:
            src = os.path.expanduser(src)
            dst = os.path.expanduser(dst)
            shutil.move(src, dst)
            return f"✅ Moved: {src} → {dst}"
        except Exception as e:
            return f"❌ Move failed: {e}"

    def delete_file(self, path: str) -> str:
        try:
            path = os.path.expanduser(path)
            if os.path.isfile(path):
                os.remove(path)
                return f"✅ Deleted file: {path}"
            elif os.path.isdir(path):
                shutil.rmtree(path)
                return f"✅ Deleted folder: {path}"
            return f"❌ Path not found: {path}"
        except Exception as e:
            return f"❌ Delete failed: {e}"

    def create_folder(self, path: str) -> str:
        try:
            os.makedirs(os.path.expanduser(path), exist_ok=True)
            return f"✅ Folder created: {path}"
        except Exception as e:
            return f"❌ Folder creation failed: {e}"

    def list_folder(self, path: str = ".") -> str:
        try:
            path = os.path.expanduser(path)
            items = os.listdir(path)
            if not items:
                return f"Folder is empty: {path}"
            lines = []
            for i in items[:40]:
                full = os.path.join(path, i)
                icon = "📁" if os.path.isdir(full) else "📄"
                lines.append(f"  {icon} {i}")
            return f"Contents of {path}:\n" + "\n".join(lines)
        except Exception as e:
            return f"❌ List failed: {e}"


class SelfUpgrader:
    """Handles self-upgrade of packages and code."""

    PACKAGES = [
        "openai", "anthropic", "gtts", "duckduckgo-search",
        "SpeechRecognition", "pywhatkit", "pyautogui", "pygame",
        "PyQt6", "elevenlabs",
    ]

    def upgrade(self) -> str:
        results = []

        # Upgrade pip packages
        try:
            result = subprocess.run(
                [sys.executable, "-m", "pip", "install", "--upgrade"] + self.PACKAGES,
                capture_output=True, text=True, timeout=180
            )
            if result.returncode == 0:
                results.append("✅ Packages upgraded successfully.")
            else:
                results.append(f"⚠️ Some packages may have failed: {result.stderr[:200]}")
        except subprocess.TimeoutExpired:
            results.append("⏱️ Upgrade timed out (may still be running).")
        except Exception as e:
            results.append(f"❌ Upgrade error: {e}")

        # Try git pull
        try:
            git_result = subprocess.run(
                ["git", "pull"], capture_output=True, text=True,
                cwd=os.path.dirname(os.path.dirname(__file__))
            )
            if "Already up to date" in git_result.stdout:
                results.append("✅ Code already up to date.")
            elif git_result.returncode == 0:
                results.append("✅ Code updated from git. Please restart.")
            else:
                results.append("ℹ️ Git pull skipped.")
        except Exception:
            results.append("ℹ️ Git not available.")

        return "\n".join(results)


def format_size(size_bytes: int) -> str:
    """Format bytes to human readable size."""
    for unit in ["B", "KB", "MB", "GB"]:
        if size_bytes < 1024:
            return f"{size_bytes:.1f} {unit}"
        size_bytes /= 1024
    return f"{size_bytes:.1f} TB"
