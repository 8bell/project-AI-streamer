"""Identity Resolution（intake）：判斷一則留言的 (platform, user_id) 是不是認識的人。

讀 persona/<id>/people.yaml，比對每個人的 accounts（type=平台、id=該平台 user_id）。
跨平台通用：YT 進來就比對 type=youtube 的帳號，未來其他平台同理。
"""

from dataclasses import dataclass, field
from pathlib import Path

import yaml

from src.config import settings

# persona/ 在 src 底下；本檔在 src/intake/，往上一層到 src
PERSONA_DIR = Path(__file__).resolve().parents[1] / "persona"


@dataclass
class Person:
    id: str                                            # 穩定內部識別（memory 等會用它 reference）
    name: str                                          # MIO 怎麼稱呼這個人
    relation: str = ""                                 # 關係
    accounts: list[dict] = field(default_factory=list)  # [{type: 平台, id: 該平台 user_id}, …]
    notes: list[str] = field(default_factory=list)     # MIO 記得的事


class IdentityResolver:
    """載入認識的人，並把 (platform, user_id) 解析成 Person。"""

    def __init__(self, persona_id: str | None = None):
        persona_id = persona_id or settings.ACTIVE_PERSONA
        self.people: list[Person] = self._load(PERSONA_DIR / persona_id / "people.yaml")

    @staticmethod
    def _load(path: Path) -> list[Person]:
        if not path.exists():
            return []
        data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
        people: list[Person] = []
        for p in (data.get("people") or []):
            people.append(Person(
                id=str(p.get("id") or p["name"]),
                name=p["name"],
                relation=p.get("relation", ""),
                accounts=[dict(a) for a in (p.get("accounts") or [])],
                notes=list(p.get("notes") or []),
            ))
        return people

    def resolve(self, platform: str, user_id: str) -> Person | None:
        """在某平台上，這個 user_id 是不是認識的人？是就回 Person，否則 None。"""
        for person in self.people:
            for acc in person.accounts:
                if acc.get("type") == platform and str(acc.get("id")) == str(user_id):
                    return person
        return None
