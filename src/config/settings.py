"""集中設定：LLM 後端與角色參數，全專案的單一真相來源。

要改模型、主機、溫度或啟用的人格，只動這一個檔案。
"""

# ── LLM 後端 ────────────────────────────────────────────────
OLLAMA_MODEL = "qwen3.5:9b-q8_0"      # 開發期用 q8_0；上週邊時可改回 qwen3.5:9b (Q4)
OLLAMA_HOST = "http://localhost:11434"
TEMPERATURE = 0.85
THINK = False                          # Qwen3 思考模式；直播要低延遲，關閉。
REQUEST_TIMEOUT = 120                   # 秒

# ── 角色 ────────────────────────────────────────────────────
ACTIVE_PERSONA = "mio"                  # 對應 persona/<id>/soul.yaml；要換人格改這裡
DEFAULT_VIEWER = "Bell"                 # 你直接打字時的預設說話者
