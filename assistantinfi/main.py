"""
╔══════════════════════════════════════════════════════════════╗
║             ∞  INFINITY AI ASSISTANT  ∞                     ║
║                                                              ║
║  A full-featured desktop AI agent with:                      ║
║    • Holographic animated UI (PyQt6)                         ║
║    • Bangla + multilingual voice support                     ║
║    • Emotion detection & reactive animations                 ║
║    • PC control (apps, mouse, keyboard)                      ║
║    • Web search & WhatsApp automation                        ║
║    • AI-powered chat (OpenAI / Anthropic)                    ║
║                                                              ║
║  Usage:                                                      ║
║    python main.py          → Launch with GUI                 ║
║    python main.py --cli    → Launch in terminal mode         ║
╚══════════════════════════════════════════════════════════════╝
"""

import sys
import os

# Fix Windows console encoding for Bangla/Unicode
if sys.platform == "win32":
    os.environ.setdefault("PYTHONIOENCODING", "utf-8")
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except Exception:
        pass

# Ensure project root is on path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def run_gui():
    """Launch the holographic GUI application."""
    from PyQt6.QtWidgets import QApplication
    from PyQt6.QtGui import QFont
    from core.assistant import InfinityAssistant
    from ui.hologram_ui import HologramUI

    app = QApplication(sys.argv)
    app.setApplicationName("Infinity AI Assistant")

    # Set default font with Bangla support
    font = QFont("Segoe UI", 10)
    font.setFamilies(["Segoe UI", "Noto Sans Bengali", "Arial"])
    app.setFont(font)

    # Create assistant
    try:
        assistant = InfinityAssistant()
    except SystemExit:
        print("\n❌ Could not start assistant. Check config.json.")
        return
    except Exception as e:
        print(f"\n❌ Error: {e}")
        assistant = None

    # Create and show window
    window = HologramUI(assistant=assistant)
    window.show()

    sys.exit(app.exec())


def run_cli():
    """Launch in CLI (terminal) mode."""
    from core.assistant import InfinityAssistant

    try:
        assistant = InfinityAssistant()
        assistant.run_cli()
    except SystemExit:
        pass
    except Exception as e:
        print(f"\n❌ Fatal error: {e}")
        import traceback
        traceback.print_exc()


def main():
    print("""
    ╔═══════════════════════════════════════╗
    ║     ∞  INFINITY AI ASSISTANT  ∞      ║
    ╚═══════════════════════════════════════╝
    """)

    if "--cli" in sys.argv:
        run_cli()
    else:
        run_gui()


if __name__ == "__main__":
    main()
