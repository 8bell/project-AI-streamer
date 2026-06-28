"""LLM 能力模組：包住 Ollama，對外給乾淨介面。

刻意做成「薄介面 + 可替換」：要換後端（雲端 API、別的本地推論）只要再寫一個
實作 LLMClient 的類別即可，pipeline 各階段完全不用動。預設值集中在 config.settings。
"""

from abc import ABC, abstractmethod

import requests

from src.config import settings


class LLMClient(ABC):
    """所有 LLM 後端的共同介面。"""

    @abstractmethod
    def chat(self, messages: list[dict]) -> str:
        """輸入 chat messages，回傳模型產生的文字。"""
        raise NotImplementedError


class OllamaClient(LLMClient):
    """本地 Ollama 後端（預設讀 config.settings）。"""

    def __init__(
        self,
        model: str = settings.OLLAMA_MODEL,
        host: str = settings.OLLAMA_HOST,
        temperature: float = settings.TEMPERATURE,
        timeout: int = settings.REQUEST_TIMEOUT,
        think: bool = settings.THINK,
    ):
        self.model = model
        self.host = host.rstrip("/")
        self.temperature = temperature
        self.timeout = timeout
        # Qwen3 系列有思考模式；直播要低延遲，預設關閉（非思考模式）。
        self.think = think

    def chat(self, messages: list[dict]) -> str:
        resp = requests.post(
            f"{self.host}/api/chat",
            json={
                "model": self.model,
                "messages": messages,
                "stream": False,
                "think": self.think,
                "options": {"temperature": self.temperature},
            },
            timeout=self.timeout,
        )
        resp.raise_for_status()
        return resp.json()["message"]["content"].strip()
