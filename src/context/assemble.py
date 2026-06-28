"""Assembler：把各 provider 的區塊 + 留言，組成送給 LLM 的 messages。

只負責「組合」——不渲染、不選擇。各區塊由 provider 自己提供（Soul/People/Rules 的 render）。
`reply` 是「依輸入源選定的 ReplyProvider」：預設文字聊天；未來 voice/visual 只是換 source，
由 orchestrator 用 source 選好再傳進來（assemble 只用不選）。「回覆方式」區塊與 few-shot 都來自它。
"""

from src.context.providers.people_provider import PeopleProvider
from src.context.providers.reply_provider import ReplyProvider
from src.context.providers.rules_provider import RulesProvider
from src.context.providers.soul_provider import SoulProvider
from src.intake.identity_resolver import Person


def build_messages(
    viewer_name: str,
    comment: str,
    soul: SoulProvider | None = None,
    rules: RulesProvider | None = None,
    person: Person | None = None,
    reply: ReplyProvider | None = None,
) -> list[dict]:
    """組出送給 LLM 的對話訊息陣列。

    結構：[system：人設 + 認識的人(若有) + 回覆方式 + 規範] + [few-shot] + [這則留言]
    reply = 依輸入源選定的 ReplyProvider（預設文字聊天）。
    """
    soul = soul or SoulProvider()
    rules = rules or RulesProvider()
    reply = reply or ReplyProvider()            # 預設文字聊天；未來由 orchestrator 依 source 選
    people = PeopleProvider(person)

    blocks = [soul.render(), people.render(), reply.render(), rules.render()]
    system_content = "\n\n".join(b for b in blocks if b)
    messages: list[dict] = [{"role": "system", "content": system_content}]

    for example in reply.few_shot:
        messages.append({"role": "user", "content": example["user"]})
        messages.append({"role": "assistant", "content": example["assistant"]})

    messages.append({"role": "user", "content": f"{viewer_name}: {comment}"})
    return messages
