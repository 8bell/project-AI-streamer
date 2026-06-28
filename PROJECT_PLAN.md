# AI VTuber 專案規劃（MIO）

> 目標：打造一個類 **Neuro-sama** 的 AI VTuber，角色名 **MIO**。
> 本文件用於跨 session 快速回顧：在做什麼、做到哪、下一步。

---

## 一、最終願景（長期）

一個即時直播的 AI VTuber，能力包含：聽（STT）、想（LLM）、說（TTS）、
虛擬形象（Live2D）、讀聊天室、記憶、串流。**核心是 LLM，週邊都是 I/O。**

---

## 二、整體架構（頂層子系統 + 概念上的回覆流程）

```
留言 → intake：辨識說話者 /（未來）決策 → context：組 prompt(人設+認識的人+規範) → modules.llm → 台詞 →（未來 TTS / V皮 / 串流）
```

- **intake（頂層子系統）**：處理進來的留言。已有 **Identity Resolution**（辨識說話者是不是認識的人）；
  未來再加正規化、移除無意義留言、決策要回什麼（回單則 / 回話題 / 閒聊）。
- **context**：把人設 / 認識的人 / 規範等來源組成 prompt（providers + assemble）。
- **modules**：能力（LLM…）。**persona**：MIO 人設資料。
- 流程由 **app.py（未來的編排器）** 依序串起各子系統；「pipeline」是概念、不是資料夾。

### 多輸入源 reply（未來擴充計畫）

每個輸入源各一份 yaml：`persona/<id>/chat_reply.yaml`、未來 `voice_reply.yaml`(無 Hook)、`visual_reply.yaml`，
結構一致（`label` + `style` + `few_shot`）。**共用同一個 `ReplyProvider`**——`ReplyProvider(source)` 載入
`<source>_reply.yaml`，不必每源一個類別。

- **source 由產出事件的管線標好**（STT→`voice`、聊天讀取→`chat`），**不是用分類器判斷**。
  語音也是先轉文字進 message，內容永遠是文字，只有「reply 指引」按 source 換。
- **選法**：orchestrator 依 `event.source` 建/取 `ReplyProvider(source)`，傳進 `assemble.build_messages(..., reply=…)`
  的通用 `reply` 參數——**assemble 只用不選**。
- ⚠️「選哪份 reply」≠「決定回哪則」：後者是 intake 的 decision/selector；選定事件後 reply 自動跟著該事件的 source 決定。
- **新增 voice 的步驟**：只要寫 `voice_reply.yaml`，呼叫 `ReplyProvider("voice")`（**連新 class 都不用加**）。現有 chat 路徑不動。
- 別混兩個軸：**platform**(youtube/twitch) 給 identity 認人用；**source**(chat/voice/visual) 給選 reply 用。

---

## 三、開發順序（由使用者決定）

1. ✅ 架構規劃（本文件）
2. ⏳ **【現在】單則留言回覆**（pipeline 最小切片）
   - 已實作並驗證跑通：app / intake.identity_resolver / context(providers: soul/reply/people/rules + assemble) / modules.llm / config(settings+rules) / persona(soul+chat_reply+people)。
   - 模型 `qwen3.5:9b-q8_0` 重測品質良好（理解 + 毒舌 + 繁體都到位）。
   - 環境雷：Windows/PowerShell 用 `|` 把中文灌進 stdin 會亂碼；
     測中文請用「硬編碼字串的 .py」或 UTF-8 檔（app.py 已強制 UTF-8 stdio）。
3. ⬜ 留言處理與決策（pipeline 前段）
4. ⬜ 內容過濾（違規審核） + 長期記憶
5. ⬜ 週邊：STT、TTS、V 皮、串流整合
6. ⬜ 進階：玩遊戲、視覺辨識、情緒

---

## 四、目前任務：單則留言回覆切片

**最短路徑**（週邊全部 stub）：
```
[打字輸入 一則留言] → [組裝 prompt（MIO 人設 + 留言）→ LLM] → [print 台詞]
```

**已鎖定的決策**
- 後端：**本地 Ollama**，VRAM 16GB（RTX 5060 Ti）。模型 **`qwen3.5:9b-q8_0`**（開發期榨品質）；
  之後加 V皮/OBS/TTS 時改回 **`qwen3.5:9b`(Q4, 6.6GB)** 騰 VRAM（只改 `settings.OLLAMA_MODEL` 一行）。
  跑非思考模式（`settings.THINK=False`）以降延遲。
- 人格：**類 Neuro-sama**（毒舌但不惡毒、幽默、跳 tone、強自我意識、會吐槽觀眾）。
- 風格：短（1–3 句）、直播口語、不要像客服、不要長篇大論。
- 回覆語言：觀眾用什麼語言就回什麼（中文回繁體、台灣用語）。
- **無上下文 / 無狀態**：不記發言史，一則進一句出（暫定）。
- **無情緒**：emotion 整個移除，很久以後再說。
- 輸出：純文字台詞（先不包 JSON）。

**關鍵技術點**
- 毒舌人格對小模型難 → soul.yaml 內放 **few-shot 範例**（留言→神回覆）錨定調性。

**專案結構**
```
src/
├── app.py                    入口：python -m src.app（從專案根目錄跑）
├── config/
│   ├── settings.py           集中設定：模型/host/溫度/think/啟用人格/預設說話者
│   └── rules.yaml            全域絕對規範（只能中文、不准脫離人設、只輸出台詞…）
├── modules/                  能力（包外部引擎/服務）
│   └── llm.py                LLM 客戶端（薄介面可換後端；未來 tts/asr/youtube/obs 並列）
├── intake/                   處理進來的留言（辨識 / 決策）
│   └── identity_resolver.py  Identity Resolution：(platform,user_id) → 認識的 Person（讀 people.yaml）
├── context/                  組 prompt 的子系統
│   ├── providers/
│   │   ├── soul_provider.py    SoulProvider：載入純人設 + render 區塊 + name
│   │   ├── reply_provider.py   ReplyProvider(source)：載入 <source>_reply.yaml 的回覆方式 + few_shot
│   │   ├── people_provider.py  PeopleProvider：把解析出的認識者 render 成區塊
│   │   └── rules_provider.py   RulesProvider：載入 config/rules.yaml 全域規範 + render 區塊
│   └── assemble.py           組裝器：把各 provider 區塊 + 留言 組成 messages（不渲染；規範擺最後）
└── persona/                  人設檔（純資料，不放 .py）
    └── mio/
        ├── soul.yaml         純人設（跨模態不變）：identity / personality / speaking_style
        ├── chat_reply.yaml   文字聊天回覆：Hook style + few_shot（語音/畫面未來各有 *_reply.yaml）
        └── people.yaml       MIO 認識的人：id/name/relation/accounts[{type,id}]/notes
```
- 啟動：`.\.venv\Scripts\python.exe -m src.app`（用專案內 .venv，勿裝進 conda base）。
- 「Bell」= 你（直接打字的預設說話者）；`名字:: 留言` 可模擬其他觀眾。
- 換人格：persona/ 下開資料夾放 soul.yaml，改 `settings.ACTIVE_PERSONA`。
- **分層規則（頂層子系統，由 app.py/編排器串起）**：`modules/`=能力(LLM/TTS/ASR/YT/OBS…)、
  `context/`=組 prompt(providers + assemble)、`persona/`=人設、`config/`=設定；
  未來 `intake/`=留言處理+決策、`core/`=框架骨架(bus/型別)。
- **內容放置慣例**：人設 → `persona/`(soul.yaml)；全域硬規則 → `config/rules.yaml`(RulesProvider)；
  其他程式需要的功能性 prompt → `config/` 的 prompt 檔並註解用途。各 context 來源各寫一個 provider。
- 依賴：requests、PyYAML（裝在 .venv）。

**驗收標準**
1. 輸入一則留言 → 印出一句有人格、夠毒舌、夠短的回覆。
2. 改 soul.yaml 人設 → 回覆語氣明顯跟著變。
3. 換 LLM 後端 → 只動 `modules/llm.py` 一個檔。

---

## 五、目前明確「先不做」的事

情緒、上下文/記憶、留言處理與決策（pipeline 前段）、TTS、STT、V 皮、串流、
玩遊戲、視覺辨識、內容過濾（違規審核）、長期向量記憶。

---

## 六、工作模式

- 本專案已進入實作（使用者已說「現在開始寫實作碼」）。
- 較大的方向 / 結構變動仍先確認再動手。
