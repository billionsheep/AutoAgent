from __future__ import annotations

from pathlib import Path

import httpx

from .config import BrainConfig
from .models import MessageEvent


class ReplyEngine:
    def __init__(self, cfg: BrainConfig) -> None:
        self.cfg = cfg
        self.system_prompt = self._load_system_prompt(cfg.system_prompt_path)

    def _load_system_prompt(self, prompt_path: str) -> str:
        path = Path(prompt_path)
        if path.exists():
            return path.read_text(encoding="utf-8").strip()
        return "你是嵌入式项目销售助手，请给出简洁可靠的回复。"

    def _fallback_reply(self, event: MessageEvent) -> str:
        return f"收到：{event.text[:120]}。我已记录你的需求，稍后给你具体参数与报价。"

    def _build_messages(self, event: MessageEvent, recent_texts: list[str]) -> list[dict[str, str]]:
        messages: list[dict[str, str]] = [{"role": "system", "content": self.system_prompt}]
        for text in recent_texts:
            messages.append({"role": "user", "content": text})
        messages.append({"role": "user", "content": event.text})
        return messages

    def _call_llm(self, messages: list[dict[str, str]]) -> str:
        if not self.cfg.llm_api_key:
            return ""

        payload = {
            "model": self.cfg.model_name,
            "temperature": 0.4,
            "max_tokens": 220,
            "messages": messages,
        }
        headers = {
            "Authorization": f"Bearer {self.cfg.llm_api_key}",
            "Content-Type": "application/json",
        }

        try:
            with httpx.Client(timeout=self.cfg.llm_timeout_sec) as client:
                resp = client.post(self.cfg.llm_api_url, headers=headers, json=payload)
                resp.raise_for_status()
                data = resp.json()
        except Exception:
            return ""

        try:
            text = data["choices"][0]["message"]["content"].strip()
        except (KeyError, IndexError, TypeError):
            return ""
        return text

    def build_reply(self, event: MessageEvent, recent_messages: list[dict[str, object]]) -> str:
        recent_texts = [str(msg["text"]) for msg in recent_messages if str(msg.get("text", "")).strip()]
        llm_reply = self._call_llm(self._build_messages(event, recent_texts))
        reply = llm_reply or self._fallback_reply(event)
        return reply[: self.cfg.max_reply_chars]
