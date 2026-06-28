"""Soul provider：載入 MIO 的人設，並提供處理過的內容（render 區塊 / name）。

只放「跨模態都不變」的人設；文字聊天的 Hook + few-shot 在 chat_reply.yaml。
"""

from pathlib import Path

import yaml

from src.config import settings

# persona/ 在 src 底下；本檔在 src/context/providers/，往上三層到 src
PERSONA_DIR = Path(__file__).resolve().parents[2] / "persona"


class SoulProvider:
    """載入並持有一個人格（persona/<id>/soul.yaml），能渲染成 prompt 區塊。"""

    def __init__(self, persona_id: str | None = None):
        persona_id = persona_id or settings.ACTIVE_PERSONA
        path = PERSONA_DIR / persona_id / "soul.yaml"
        data = yaml.safe_load(path.read_text(encoding="utf-8"))

        self.name: str = data["name"]                                   # 角色顯示名
        self.identity: str = (data.get("identity") or "").strip()       # 核心設定
        self.personality: list[str] = list(data.get("personality") or [])
        self.speaking_style: list[str] = list(data.get("speaking_style") or [])

    def render(self) -> str:
        """把人設渲染成 system prompt 的「人設區塊」。"""
        blocks: list[str] = []
        if self.identity:
            blocks.append(self.identity)
        if self.personality:
            blocks.append("# 個性\n" + "\n".join(f"- {p}" for p in self.personality))
        if self.speaking_style:
            blocks.append("# 說話風格\n" + "\n".join(f"- {s}" for s in self.speaking_style))
        return "\n\n".join(blocks)
