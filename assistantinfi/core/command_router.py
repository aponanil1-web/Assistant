"""
Infinity AI — Command Router
Routes user commands to appropriate handlers (local PC commands vs AI).
"""

import datetime
import os
import sys


class CommandRouter:
    """Routes user commands to PC control, file management, or AI."""

    def __init__(self, pc_controller, file_manager, whatsapp_controller,
                 web_searcher, upgrader):
        self.pc = pc_controller
        self.fm = file_manager
        self.wa = whatsapp_controller
        self.search = web_searcher
        self.upgrader = upgrader

    def route(self, text: str) -> str | None:
        """
        Attempt to handle the command locally.
        Returns result string if handled, None if AI should process it.
        """
        t = text.lower().strip()

        # ── Screenshot ────────────────────────────────────────────────────
        if any(w in t for w in ["screenshot", "স্ক্রিনশট", "ছবি তোল"]):
            return self.pc.take_screenshot()

        # ── Open App ──────────────────────────────────────────────────────
        if t.startswith(("open ", "খুলে দাও ", "চালু করো ", "শুরু করো ", "ওপেন ")):
            app = text.split(" ", 1)[-1].strip()
            return self.pc.open_app(app)

        # ── Close App ─────────────────────────────────────────────────────
        if t.startswith(("close ", "বন্ধ করো ", "বন্ধ করে দাও ")):
            app = text.split(" ", 1)[-1].strip()
            return self.pc.close_app(app)

        # ── Desktop listing ───────────────────────────────────────────────
        if "desktop" in t and any(w in t for w in ["list", "show", "কী আছে", "দেখাও"]):
            return self.pc.list_desktop()

        # ── Mouse control ─────────────────────────────────────────────────
        if t.startswith(("move mouse", "মাউস মুভ")):
            return self.pc.move_mouse(text)

        # ── Type text ─────────────────────────────────────────────────────
        if t.startswith(("type ", "টাইপ করো ")):
            content = text.split(" ", 1)[-1].strip()
            return self.pc.type_text(content)

        # ── File operations ───────────────────────────────────────────────
        if t.startswith(("copy ", "কপি করো ")):
            parts = text.split(" ")
            if len(parts) >= 3:
                return self.fm.copy_file(parts[1], parts[2])

        if t.startswith(("move ", "সরিয়ে দাও ")):
            parts = text.split(" ")
            if len(parts) >= 3:
                return self.fm.move_file(parts[1], parts[2])

        if t.startswith(("delete ", "মুছে ফেলো ", "remove ")):
            path = text.split(" ", 1)[-1].strip()
            return self.fm.delete_file(path)

        if t.startswith(("list ", "ls ", "dir ")):
            path = text.split(" ", 1)[-1].strip() if len(text.split()) > 1 else "."
            return self.fm.list_folder(path)

        if t.startswith(("mkdir ", "create folder ", "ফোল্ডার তৈরি করো ")):
            path = text.split(" ", 1)[-1].strip()
            return self.fm.create_folder(path)

        # ── WhatsApp ──────────────────────────────────────────────────────
        if any(w in t for w in ["whatsapp", "হোয়াটসঅ্যাপ", "ওয়াটস অ্যাপ"]):
            parts = text.split(" ")
            if len(parts) >= 3:
                phone = parts[1]
                message = " ".join(parts[2:])
                return self.wa.send_message(phone, message)
            return "Format: whatsapp +880XXXXXXXXXX your message here"

        # ── Self Upgrade ──────────────────────────────────────────────────
        if any(w in t for w in ["upgrade", "আপগ্রেড", "আপডেট", "update yourself"]):
            return self.upgrader.upgrade()

        # ── Time/Date ─────────────────────────────────────────────────────
        if any(w in t for w in ["time", "date", "সময়", "তারিখ", "কয়টা বাজে", "এখন কয়টা"]):
            now = datetime.datetime.now()
            return f"🕐 {now.strftime('%A, %d %B %Y — %I:%M %p')}"

        # ── Web Search ────────────────────────────────────────────────────
        if t.startswith(("search ", "খুঁজো ", "খোঁজো ", "find online ")):
            query = text.split(" ", 1)[-1].strip()
            return self.search.search(query)

        # ── System commands ───────────────────────────────────────────────
        if t in ["shutdown", "কম্পিউটার বন্ধ করো"]:
            return self.pc.shutdown()

        if t in ["restart", "রিস্টার্ট"]:
            return self.pc.restart()

        if t in ["lock", "lock screen", "লক করো"]:
            return self.pc.lock_screen()

        # Not a local command — let AI handle it
        return None
