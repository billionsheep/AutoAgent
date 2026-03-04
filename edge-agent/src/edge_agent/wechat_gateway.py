from __future__ import annotations

import subprocess
from pathlib import Path


SCRIPT_DIR = Path(__file__).resolve().parents[2] / "applescript"


def activate_wechat() -> bool:
    result = subprocess.run(
        ["osascript", str(SCRIPT_DIR / "activate_wechat.scpt")],
        check=False,
        capture_output=True,
        text=True,
    )
    return result.returncode == 0


def get_active_chat_title() -> str:
    result = subprocess.run(
        ["osascript", str(SCRIPT_DIR / "get_active_chat_title.scpt")],
        check=False,
        capture_output=True,
        text=True,
    )
    return result.stdout.strip()


def send_text_message(text: str) -> bool:
    result = subprocess.run(
        ["osascript", str(SCRIPT_DIR / "send_message.scpt"), text],
        check=False,
        capture_output=True,
        text=True,
    )
    return result.returncode == 0
