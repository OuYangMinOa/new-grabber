# 老K拆新聞 — AI Podcast Generator

自動化 Podcast 生成系統，輸入一個新聞主題，全自動產出帶有陰謀論視角的中文 Podcast 腳本、語音合成音訊，並上傳至 SoundOn FM。

## 功能

- 透過 Google Gemini + Google Search 自動研究新聞主題
- 以「老K」陰謀論分析師人設生成 Podcast 腳本（5500–7500 字）
- 使用 edge-tts 合成語音，自動切段、合併並正規化音量（−16 LUFS）
- 透過 Playwright 自動上傳至 SoundOn FM

## 系統需求

- Python 3.11+
- [uv](https://docs.astral.sh/uv/) 套件管理器
- ffmpeg（音訊處理）

## 安裝

```bash
# 安裝 Python 依賴
uv sync

# 安裝 Playwright 瀏覽器
playwright install chromium
```

## 設定

建立 `.env` 檔案並填入以下內容：

```env
GEMINI_API_KEY=your_gemini_api_key
SOUNDON_EMAIL=your_soundon_email
SOUNDON_PASSWORD=your_soundon_password
SOUNDON_PODCAST_ID=your_podcast_id
```

> `SOUNDON_PODCAST_ID` 可在 SoundOn FM 創作者後台的 Podcast 頁面 URL 中找到。

## 使用方式

```bash
python main.py
```

執行後輸入新聞主題，系統將依序完成研究、分析、腳本生成、語音合成與上傳。

## 輸出檔案

```
output/{YYYY-MM-DD}/
├── title.txt           # 節目標題（15–25 字）
├── introduction.txt    # 開場白（130–170 字）
├── news.txt            # 完整腳本
├── description.txt     # Podcast 簡介（200–300 字）
└── laok_analysis.txt   # 老K分析報告（中間產物）

sounds/s1e{N}.mp3       # 最終正規化音訊
```

## 設定調整

所有 LLM 與流程參數均在 `config.yaml` 中設定：

| 參數 | 說明 |
|------|------|
| `model.name` | Gemini 模型名稱 |
| `temperature` | 各階段創意度（研究階段低、腳本生成階段高） |
| `search.lookback_days` | 新聞搜尋回溯天數 |
| `script.word_count_min/max` | 腳本目標字數範圍 |
| `voice.*` | TTS 語音、語速、音調設定 |

## 流程架構

```
主題輸入
  ↓ Phase 1：搜尋近期新聞（7–10 篇）
  ↓ Phase 2：識別需要補強的證據缺口
  ↓ Phase 3：抓取補強證據
  ↓ Phase 4：老K陰謀論視角分析
  ↓ Phase 4.5：追查可疑線索
  ↓ Phase 5：生成結構化腳本
  ↓ 語音合成 → 音訊合併 → 音量正規化
  ↓ 自動上傳 SoundOn FM
```
