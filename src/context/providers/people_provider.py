"""People provider：把「現在跟 MIO 說話的人」render 成 prompt 區塊。

收到 Identity Resolution 解析出的 Person（認識的人）就 render；None（陌生人）回空字串。
"""

from src.intake.identity_resolver import Person


class PeopleProvider:
    """把一個（已解析出的）認識的人，渲染成 prompt 區塊。"""

    def __init__(self, person: Person | None = None):
        self.person = person

    def render(self) -> str:
        p = self.person
        if not p:
            return ""
        lines = [f"- 名字：{p.name}", f"- 關係：{p.relation}"]
        if p.notes:
            lines.append("- 你記得：" + "；".join(p.notes))
        return "# 現在跟你說話的人（你認識他）\n" + "\n".join(lines)
