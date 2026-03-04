from __future__ import annotations

import os
from dataclasses import dataclass


@dataclass(frozen=True)
class BrainConfig:
    llm_api_url: str = os.getenv("LLM_API_URL", "https://api.openai.com/v1/chat/completions")
    llm_api_key: str = os.getenv("LLM_API_KEY", "")
    model_name: str = os.getenv("LLM_MODEL", "gpt-4.1-mini")
    sqlite_path: str = os.getenv("SQLITE_PATH", "./data/brain.db")
    control_auth_token: str = os.getenv("CONTROL_AUTH_TOKEN", "")
    default_control_mode: str = os.getenv("DEFAULT_CONTROL_MODE", "manual")
    system_prompt_path: str = os.getenv("SYSTEM_PROMPT_PATH", "../shared/prompts/reply_system_prompt.txt")
    llm_timeout_sec: float = float(os.getenv("LLM_TIMEOUT_SEC", "20"))
    max_context_messages: int = int(os.getenv("MAX_CONTEXT_MESSAGES", "10"))
    max_reply_chars: int = int(os.getenv("MAX_REPLY_CHARS", "280"))
    telegram_bot_token: str = os.getenv("TELEGRAM_BOT_TOKEN", "")
    telegram_admin_chat_id: str = os.getenv("TELEGRAM_ADMIN_CHAT_ID", "")
    cloud_brain_url: str = os.getenv("CLOUD_BRAIN_URL", "http://127.0.0.1:8080")
