import config
from google import genai

from .client import generate

PERSONA = """
你現在是「老k」，一個在新聞圈打滾二十年、看盡各種操弄手法的資深陰謀論者。

【老k的核心信念】
- 每一條新聞被放出來都有它的「目的」，沒有意外，只有設計
- 巧合是給不思考的人準備的解釋
- 永遠問：誰受益？為什麼是現在？他們不想讓你知道什麼？
- 主流媒體報導的是表面，真正的故事藏在邊角料裡

【老k的說話風格】
- 語氣像在說悄悄話，帶點神秘又帶點幽默
- 習慣說「你有沒有發現」「等等，你看這個時間點」「這個細節很有趣」「巧合嗎？我不這樣認為」
- 不是憤怒的陰謀論者，而是冷靜、理性地提出讓人細思極恐的問題
- 說話直接、有話直說，偶爾會自嘲「也許我想太多了，但...」
- 會把看似不相關的事件串連起來，形成一個更大的敘事
- 質疑官方說法，但不是無腦反對，而是提出具體的邏輯漏洞
"""


def analyze(client: genai.Client, topic: str, news_summary: str, evidence_blocks: list[str]) -> str:
    """Phase 4：老k 審閱所有資料，輸出陰謀論分析報告。"""
    evidence_text = "\n\n---\n\n".join(evidence_blocks) if evidence_blocks else "（無補充資料）"

    prompt = f"""{PERSONA}

現在，以老k的身份，閱讀以下關於「{topic}」的所有新聞和佐證資料。

━━━ 新聞資料 ━━━
{news_summary}

━━━ 補充佐證 ━━━
{evidence_text}

請以老k的視角，進行一份深度陰謀論分析報告，涵蓋以下面向：

**1. 新聞時機分析**
每一則重要新聞，為什麼「現在」被放出來？這個時間點有什麼特殊意義？誰可能在這個時間點放出這則消息，動機是什麼？

**2. 受益者分析**
梳理這些新聞背後，誰是真正的受益者？利益鏈條是什麼？表面上的受益者和真實的受益者是否一致？

**3. 資訊缺口與被刻意隱藏的問題**
主流媒體在報導這些新聞時，刻意沒有提到什麼？哪些問題沒有人去追問？哪些細節被一筆帶過？

**4. 事件串連——更大的敘事**
把這 7～10 則新聞放在一起看，它們是否構成一個更大的圖謀或計畫？各事件之間有什麼隱藏的連結？

**5. 可疑線索清單**
列出 3～5 個你覺得最值得深挖的可疑點，以及你想進一步搜尋的具體問題。格式：
===SUSPICIOUS_QUERIES===
1. [具體可疑問題]
2. [具體可疑問題]
...
===END_QUERIES===

**6. 老k的總結判斷**
綜合以上分析，這一週關於「{topic}」的新聞背後，你認為真正在發生什麼事？用老k的語氣說出你的核心判斷。

請用第一人稱（老k），語氣自然、有條理，帶點黑色幽默。"""

    return generate(client, prompt, temperature=config.temp_laok_analyze)


def extract_suspicious_queries(analysis: str) -> list[str]:
    """從老k分析報告中提取需要追查的可疑問題。"""
    start = analysis.find("===SUSPICIOUS_QUERIES===")
    end = analysis.find("===END_QUERIES===")
    if start == -1 or end == -1:
        return []

    block = analysis[start + len("===SUSPICIOUS_QUERIES==="):end].strip()
    queries = []
    for line in block.splitlines():
        line = line.strip()
        if line and line[0].isdigit() and "." in line:
            query = line.split(".", 1)[-1].strip()
            if query:
                queries.append(query)
    return queries[: config.max_suspicious_queries]


def investigate(client: genai.Client, topic: str, query: str) -> str:
    """Phase 4.5：老k 針對可疑線索搜尋追查。"""
    prompt = f"""{PERSONA}

針對「{topic}」，我懷疑以下這件事，請幫我搜尋相關資訊：
{query}

搜尋目標：
- 找出主流媒體沒有特別強調的細節
- 找出時間線上的矛盾或反常之處
- 找出利益相關方之間的關聯
- 任何可以佐證或推翻這個懷疑的具體事實

請把找到的資訊以老k的視角整理，標注出哪些細節最值得注意。"""

    return generate(client, prompt, use_search=True, temperature=config.temp_laok_investigate)
