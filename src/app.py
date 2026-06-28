"""測試入口：打字模擬一則留言 → 跑回覆 pipeline → 印出台詞。

用法（從專案根目錄）:
    python -m src.app

輸入格式:
    直接打字               → 直接當成「Bell」（你）對 AI 說的話
    名字:: 留言            → 模擬其他觀眾（例: 小明:: 妳好笨）
    /quit 或 /exit         → 離開

前置需求:
    1. 已安裝並啟動 Ollama（ollama serve）
    2. 已下載模型（ollama pull qwen3.5:9b-q8_0）
"""

import sys

import requests

from src.config.settings import DEFAULT_VIEWER
from src.modules.llm import OllamaClient
from src.context.assemble import build_messages
from src.context.providers.reply_provider import ReplyProvider
from src.context.providers.rules_provider import RulesProvider
from src.context.providers.soul_provider import SoulProvider
from src.intake.identity_resolver import IdentityResolver

QUIT_COMMANDS = {"/quit", "/exit", "quit", "exit"}


def parse_input(line: str) -> tuple[str, str]:
    """解析輸入，回傳 (說話者, 留言)。預設說話者為 Bell；「名字:: 留言」可指定其他人。"""
    if "::" in line:
        name, comment = line.split("::", 1)
        name, comment = name.strip(), comment.strip()
        if name and comment:
            return name, comment
    return DEFAULT_VIEWER, line.strip()


def main() -> None:
    # Windows 終端機中文輸入/輸出強制 UTF-8，避免亂碼。
    for stream in (sys.stdin, sys.stdout):
        try:
            stream.reconfigure(encoding="utf-8")
        except (AttributeError, ValueError):
            pass

    soul = SoulProvider()
    rules = RulesProvider()
    reply_provider = ReplyProvider("chat")      # 現在固定 chat；未來依 event.source 選
    resolver = IdentityResolver()
    client = OllamaClient()

    print(f"=== {soul.name} 直播測試台 ===")
    print(f"你現在是「{DEFAULT_VIEWER}」，直接打字跟 {soul.name} 說話。"
          "要模擬其他觀眾用「名字:: 留言」。輸入 /quit 離開。\n")

    while True:
        try:
            line = input(f"{DEFAULT_VIEWER}> ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\n掰掰～")
            break

        if not line:
            continue
        if line.lower() in QUIT_COMMANDS:
            print("掰掰～")
            break

        viewer_name, comment = parse_input(line)
        # 打字測試台 = local 平台；user_id 就是輸入的名字。真實平台改傳該平台的 user_id。
        person = resolver.resolve("local", viewer_name)
        messages = build_messages(viewer_name, comment, soul, rules, person, reply_provider)

        try:
            reply = client.chat(messages)
        except requests.exceptions.ConnectionError:
            print("⚠️  連不上 Ollama。請先執行 `ollama serve`，並確認已 `ollama pull qwen3.5:9b-q8_0`。\n")
            continue
        except requests.exceptions.RequestException as e:
            print(f"⚠️  呼叫模型出錯：{e}\n")
            continue

        print(f"🎤 {soul.name}: {reply}\n")


if __name__ == "__main__":
    main()
