import asyncio
import sys
from datetime import datetime

from dotenv import load_dotenv
from rich.console import Console
from rich.panel import Panel
from rich.rule import Rule

import config
import output
from agent import client as agent_client
from agent import laok, researcher, writer
from src import sound_builder, uploader

load_dotenv()

console = Console()

def grab() -> tuple[str, str, str, str, str]:
    console.print(Panel.fit(
        "[bold blue]AI 口說新聞稿生成器[/bold blue]\n"
        "[dim]Powered by Google Gemini  ·  主持：老k[/dim]",
        border_style="blue",
        padding=(1, 4),
    ))

    console.print("\n請輸入您想探討的[bold]新聞方向、主題或議題[/bold]：")
    topic = input(">>> ").strip()
    if not topic:
        console.print("[red]錯誤：請輸入有效的主題。[/red]")
        sys.exit(1)

    client = agent_client.get_client()
    date_str = datetime.now().strftime("%Y-%m-%d")
    filepathname = f"s{sound_builder.get_next_index()}"

    console.print(f"\n[cyan]主題：{topic}[/cyan]")
    console.print(f"[cyan]日期：{date_str}[/cyan]\n")
    console.print(f"[cyan]集數：{filepathname}[/cyan]\n")

    # Phase 1：搜尋新聞
    console.print(Rule("[bold]Phase 1[/bold] 搜尋過去一週相關新聞"))
    with console.status("正在搜尋新聞（7～10篇）...", spinner="dots"):
        news_summary = researcher.fetch_recent_news(client, topic)
    console.print(f"[green]✓[/green] 新聞搜尋完成（約 {len(news_summary)} 字）\n")

    # Phase 2：識別佐證需求
    console.print(Rule("[bold]Phase 2[/bold] 分析需要補強的佐證面向"))
    with console.status("分析中...", spinner="dots"):
        evidence_queries = researcher.identify_evidence_needs(client, topic, news_summary)
    if evidence_queries:
        console.print(f"[green]✓[/green] 發現 {len(evidence_queries)} 個需要補充的面向：")
        for i, q in enumerate(evidence_queries, 1):
            console.print(f"   {i}. {q}")
    console.print()

    # Phase 3：搜尋佐證
    console.print(Rule("[bold]Phase 3[/bold] 搜尋補充佐證資料"))
    evidence_blocks: list[str] = []
    for i, query in enumerate(evidence_queries, 1):
        with console.status(f"搜尋佐證 {i}/{len(evidence_queries)}：{query[:30]}...", spinner="dots"):
            block = researcher.fetch_evidence(client, topic, query)
        evidence_blocks.append(f"【佐證 {i}】{query}\n{block}")
        console.print(f"[green]✓[/green] 佐證 {i} 搜尋完成")
    console.print()

    # Phase 4：老k 分析
    console.print(Rule("[bold]Phase 4[/bold] [red]老k[/red] 陰謀論分析"))
    with console.status("[red]老k 正在審閱所有資料...[/red]", spinner="dots"):
        laok_analysis = laok.analyze(client, topic, news_summary, evidence_blocks)
    console.print(f"[green]✓[/green] 老k 分析完成（約 {len(laok_analysis)} 字）")

    suspicious_queries = laok.extract_suspicious_queries(laok_analysis)
    if suspicious_queries:
        console.print(f"[red]老k[/red] 發現 [bold]{len(suspicious_queries)}[/bold] 個可疑線索需要追查：")
        for i, q in enumerate(suspicious_queries, 1):
            console.print(f"   [red]{i}.[/red] {q}")
    console.print()

    # Phase 4.5：老k 追查可疑線索
    laok_intel_blocks: list[str] = []
    if suspicious_queries:
        console.print(Rule("[bold]Phase 4.5[/bold] [red]老k[/red] 追查可疑線索"))
        for i, query in enumerate(suspicious_queries, 1):
            with console.status(f"[red]老k 調查中 {i}/{len(suspicious_queries)}：[/red]{query[:28]}...", spinner="dots"):
                intel = laok.investigate(client, topic, query)
            laok_intel_blocks.append(f"【老k調查 {i}】{query}\n{intel}")
            console.print(f"[green]✓[/green] 老k 調查 {i} 完成")
        console.print()

    # Phase 5：生成口說稿
    console.print(Rule("[bold]Phase 5[/bold] 生成老k 口說新聞稿（目標 6000～7000 字）"))
    with console.status("生成中，請稍候...", spinner="dots"):
        content = writer.generate_script(
            client, topic, news_summary, evidence_blocks, laok_analysis, laok_intel_blocks
        )
    script_len = len(content.get("script", ""))
    color = "green" if config.word_count_min <= script_len <= config.word_count_max else "yellow"
    console.print(f"[{color}]✓[/{color}] 新聞稿生成完成，共 [{color}]{script_len}[/{color}] 字\n")

    # 儲存輸出
    console.print(Rule("[bold]儲存輸出檔案[/bold]"))
    output_dir = output.save(filepathname, content, laok_analysis)

    console.print(Panel.fit(
        f"[bold yellow]{content.get('title', '（無標題）')}[/bold yellow]",
        title="本集標題",
        border_style="yellow",
        padding=(0, 2),
    ))

    console.print(f"\n[bold green]完成！[/bold green] 所有檔案已儲存至 [cyan]{output_dir}[/cyan]")
    console.print(f"  • output/{filepathname}/title.txt")
    console.print(f"  • output/{filepathname}/introduction.txt")
    console.print(f"  • output/{filepathname}/news.txt        [dim]← 老k 獨白口說稿[/dim]")
    console.print(f"  • output/{filepathname}/description.txt")
    console.print(f"  • output/{filepathname}/laok_analysis.txt  [dim]← 老k 原始分析報告[/dim]\n")

    return (f"output/{filepathname}/title.txt", 
            f"output/{filepathname}/introduction.txt", 
            f"output/{filepathname}/news.txt",
            f"output/{filepathname}/description.txt", 
            f"output/{filepathname}/laok_analysis.txt")

if __name__ == "__main__":
    # title, introduction, news, description, laok_analysis = grab()
    title = r"output\2026-04-19\title.txt"
    introduction = r"output\2026-04-19\introduction.txt"
    news = r"output\2026-04-19\news.txt"
    title_str = open(title, "r", encoding="utf-8").read()
    description_str = open(introduction, "r", encoding="utf-8").read()
    asyncio.run(sound_builder.build_podcast(script_path=news))
    # uploader.main(title_str, description_str)
    console.print(Panel.fit(
        "[bold green]全部流程完成！[/bold green]\n"
        "口說稿已生成並合成音檔，並上傳至 SoundOn FM\n",
        border_style="green",
        padding=(1, 4),
    ))