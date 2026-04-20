from datetime import datetime, timedelta

import config
from google import genai

from .client import generate


def fetch_recent_news(client: genai.Client, topic: str) -> str:
    """Phase 1：搜尋過去幾天 7～10 篇相關新聞。"""
    today = datetime.now()
    week_ago = today - timedelta(days=config.lookback_days)

    prompt = f"""你是一位資深新聞研究員。請使用 Google 搜尋，找出 **{week_ago.strftime('%Y/%m/%d')} 到 {today.strftime('%Y/%m/%d')}** 這一週內，關於「{topic}」的 7 到 10 篇重要新聞報導。

對每篇新聞，請整理出：
- 【標題】
- 【來源與日期】
- 【核心內容】：200～300 字的詳細摘要，包含事件經過、數字、人物、地點
- 【重要引述或數據】：若有官員、專家、機構的聲明或統計，請完整摘錄

要求：
1. 涵蓋不同面向（例如：政治、經濟、社會影響、各方反應）
2. 優先選擇具體事件、數據明確的報導
3. 若有台灣在地觀點，優先納入
4. 確保每篇新聞彼此不重複"""

    return generate(client, prompt, use_search=True, temperature=config.temp_fetch_news)


def identify_evidence_needs(client: genai.Client, topic: str, news_summary: str) -> list[str]:
    """Phase 2：分析新聞，列出需要補強的佐證面向。"""
    prompt = f"""根據以下關於「{topic}」的新聞摘要，請判斷有哪些面向的佐證資料還不夠充分，需要進一步搜尋。

新聞摘要：
{news_summary}

請列出 2～4 個需要補充搜尋的具體問題（用以強化新聞稿的深度與可信度），格式如下：
1. [具體搜尋問題]
2. [具體搜尋問題]
...

只列問題，不需要其他說明。"""

    raw = generate(client, prompt, temperature=config.temp_evidence_needs)
    queries = []
    for line in raw.splitlines():
        line = line.strip()
        if line and line[0].isdigit() and "." in line:
            query = line.split(".", 1)[-1].strip()
            if query:
                queries.append(query)
    return queries[: config.max_evidence_queries]


def fetch_evidence(client: genai.Client, topic: str, query: str) -> str:
    """Phase 3：針對單一問題搜尋具體佐證。"""
    prompt = f"""針對「{topic}」主題，請搜尋以下問題：
{query}

請提供：
- 具體數據或統計（含來源與日期）
- 專家或官方的意見與聲明
- 相關背景脈絡

資料需具體可信，請標注出處。"""

    return generate(client, prompt, use_search=True, temperature=config.temp_fetch_evidence)
