"""Rules provider：載入全域絕對規範（config/rules.yaml），渲染成 prompt 區塊。

全域規則：套用所有人設，與 persona 無關。render 出的區塊由 assemble 放在 system prompt
偏後、語氣強硬，確保模型把這些硬限制記牢。
"""

from pathlib import Path

import yaml

# config/ 在 src 底下；本檔在 src/context/providers/，往上三層到 src
RULES_PATH = Path(__file__).resolve().parents[2] / "config" / "rules.yaml"


class RulesProvider:
    """載入並持有全域絕對規範，能渲染成 prompt 區塊。"""

    def __init__(self):
        data = yaml.safe_load(RULES_PATH.read_text(encoding="utf-8"))
        self.rules: list[str] = list(data.get("rules") or [])

    def render(self) -> str:
        if not self.rules:
            return ""
        body = "\n".join(f"- {r}" for r in self.rules)
        return "# 絕對規範（任何情況都必須遵守，優先於以上所有設定）\n" + body
