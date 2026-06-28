"""Reply provider：載入某個輸入源的回覆方式（style 指引 + few-shot）。

每個輸入源一份 persona/<id>/<source>_reply.yaml（chat_reply.yaml、未來 voice_reply.yaml…），
結構都一樣（label + style + few_shot），所以用同一個 class 參數化 source——不必每源一個類別。
"""

from pathlib import Path

import yaml

from src.config import settings

# persona/ 在 src 底下；本檔在 src/context/providers/，往上三層到 src
PERSONA_DIR = Path(__file__).resolve().parents[2] / "persona"


class ReplyProvider:
    """載入某輸入源的回覆方式：style（指引，render 成區塊）+ few_shot。"""

    def __init__(self, source: str = "chat", persona_id: str | None = None):
        persona_id = persona_id or settings.ACTIVE_PERSONA
        self.source = source
        path = PERSONA_DIR / persona_id / f"{source}_reply.yaml"
        data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
        self.label: str = data.get("label") or ""
        self.style: list[str] = list(data.get("style") or [])
        self.few_shot: list[dict] = [dict(x) for x in (data.get("few_shot") or [])]

    def render(self) -> str:
        """把回覆指引渲染成 system prompt 的「回覆方式」區塊。"""
        if not self.style:
            return ""
        header = f"# 回覆方式（{self.label}）" if self.label else "# 回覆方式"
        return header + "\n" + "\n".join(f"- {s}" for s in self.style)
