from datetime import datetime

import config
from google import genai

from .client import generate
from .laok import PERSONA as LAOK_PERSONA

_MARKERS = ["===TITLE===", "===INTRODUCTION===", "===SCRIPT===", "===DESCRIPTION==="]


def generate_script(
    client: genai.Client,
    topic: str,
    news_summary: str,
    evidence_blocks: list[str],
    laok_analysis: str,
    laok_intel_blocks: list[str],
) -> dict[str, str]:
    """Phase 5：整合所有資料，生成老k 獨白口說稿。"""
    today_str = datetime.now().strftime("%Y年%m月%d日")
    evidence_text = "\n\n---\n\n".join(evidence_blocks) if evidence_blocks else "（無補充資料）"
    laok_intel_text = "\n\n---\n\n".join(laok_intel_blocks) if laok_intel_blocks else "（無調查資料）"

    prompt = f"""今天是 {today_str}，請以「老k」的身份，製作一份獨白式口說新聞節目稿件。

{LAOK_PERSONA.strip()}

━━━ 新聞資料 ━━━
{news_summary}

━━━ 補充佐證 ━━━
{evidence_text}

━━━ 老k 的分析報告 ━━━
{laok_analysis}

━━━ 老k 調查到的可疑線索 ━━━
{laok_intel_text}

━━━ 製作要求 ━━━

請依序產出以下四個區塊，嚴格使用分隔標記：

===TITLE===
吸引人的節目標題，15～25 字，要帶有懸疑感或雙關，反映「新聞表面 vs 水面下」的張力。

===INTRODUCTION===
老k 的節目開場獨白，130～170 字。用老k 的語氣自我介紹今天的主題，讓聽眾知道這集要從什麼角度切入，結尾甩出一個讓人想繼續聽的懸念句。

===SCRIPT===
老k 一人獨白的完整口說新聞稿，目標 6000～7000 字。結構如下：

1. **開場引子**（150～200字）
   老k 用一個具體事件、數字或弔詭的「巧合」吊起聽眾胃口，說明為什麼這週的新聞讓他睡不著覺。

2. **背景說明**（400～500字）
   老k 用自己的方式交代來龍去脈，夾帶對官方敘事的質疑，讓不熟悉的聽眾也能快速進入狀況。

3. **逐則新聞解讀**（每則 600～800字，共 4～5 則）
   每則結構：
   - 老k 報導事件的基本事實（但用懷疑的眼光描述）
   - 老k 質疑這則新聞的發布時機：「為什麼是現在？」
   - 老k 分析受益者：「你仔細想想，這件事誰得到好處？」
   - 老k 點出被隱藏的資訊或沒人追問的問題
   - 老k 把這則新聞和其他事件連結，暗示更大的圖謀

4. **老k 串連時刻**（500～700字）
   老k 把本週所有新聞串成一個完整的敘事，提出他認為正在發生的「更大的事」。語氣可以像在跟老朋友說秘密，也可以像在法庭上做結辯。

5. **各方觀點的真相**（400～500字）
   老k 分析各方的公開立場，判斷哪些是真的、哪些是煙幕彈、哪些是被安排出來的反應。

6. **台灣或在地關聯**（300～400字）
   老k 說明這件事對台灣的「表面影響」和他認為的「真實意圖」。

7. **結語**（200～300字）
   老k 做出今天的總結判斷，最後丟出一個還沒有答案的問題，讓聽眾帶著這個疑問離開。

【寫作風格】
- 全程老k一人獨白，直接對聽眾說話，像在私下跟你講內幕
- 語氣自然、帶幽默感、有點欠揍但讓人信服
- 數字要念出來（「三千億」而非「3,000億」）
- 常用「你有沒有發現」「這裡有意思了」「等等，你看這個時間點」「巧合嗎？我不這樣認為」等老k慣用語
- 不需要標注說話者，直接寫稿

===DESCRIPTION===
節目描述，200～300 字，適合 Podcast 或 YouTube 說明欄。說明這集有哪些新聞、老k 從哪些角度質疑、適合哪類聽眾。末尾加上：「老k 的觀點為個人推測與詮釋，請聽眾自行判斷。」"""

    raw = generate(client, prompt, temperature=config.temp_writer)
    return _parse(raw)


def _parse(raw: str) -> dict[str, str]:
    result = {}
    for i, marker in enumerate(_MARKERS):
        key = marker.strip("=").lower()
        start = raw.find(marker)
        if start == -1:
            result[key] = ""
            continue
        start += len(marker)
        end = raw.find(_MARKERS[i + 1]) if i + 1 < len(_MARKERS) else len(raw)
        result[key] = raw[start:end].strip()
    return result
