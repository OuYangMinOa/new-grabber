from playwright.sync_api  import sync_playwright  
import time
from glob import glob
import os
import datetime
from dotenv import load_dotenv

from rich.console import Console
from rich.rule import Rule
from rich.panel import Panel

console = Console()

load_dotenv()

def get_se_name() -> str:
    start_index = 1
    while True:
        this_file1 = f"sounds/s1e{start_index}.mp3"
        this_file2 = f"sounds/s1E{start_index}.mp3"
        if os.path.exists(this_file1) or os.path.exists(this_file2) :
            start_index += 1
            continue
        else:
            return f"sounds/s1e{start_index-1}.mp3"

def start(title: str, discribe : str):
    file_name = get_se_name()
    base_filename = os.path.basename(file_name)
    season = base_filename[1:2]
    epsode = base_filename.split(".")[0][3:]
    console.print(f"準備上傳：{file_name}，標題：{title}，描述：{discribe}，季數：{season}，集數：{epsode}")

    pub_date = (datetime.datetime.now() + datetime.timedelta(hours=12)).strftime("%Y-%m-%d 08:00:00")

    console.print(f"發布日期：{pub_date}")

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False) 
        page = browser.new_page() 
        page.goto("https://host.soundon.fm/app/podcasts") # 前往google
        page.get_by_placeholder("Email").fill(os.getenv("SOUNDON_EMAIL"))
        page.get_by_placeholder("密碼").fill(os.getenv("SOUNDON_PASSWORD"))
        page.get_by_text("登 入").click()
        time.sleep(10)
        page.get_by_role("link", name=os.getenv("SOUNDON_PODCAST_ID")).click()
        page.get_by_text("單集列表").click()
        page.get_by_text("新增單集").click()
        time.sleep(3)
        page.locator('//*[@id="title"]').fill(title)
        page.locator('//*[@id="rc-tabs-0-panel-1"]/div[3]/div/div[2]/div/div/div/div[2]/div[1]').fill(discribe)
        page.locator('//*[@id="exclusiveType"]/label[1]/span[1]/input').check()
        page.locator('//*[@id="itunesEpisode"]').fill(epsode)
        page.locator('//*[@id="itunesSeason"]').fill(season)
        page.locator('//*[@id="daiStatus"]/label[1]/span[1]/input').check()
        page.locator('//*[@id="daiMiddleStatus"]/label[1]/span[1]/input').check()

        pub = page.locator('//*[@id="publishDate"]')
        pub.click()
        pub.fill(pub_date)
        pub.press("Enter")

        page.locator('//*[@id="rc-tabs-0-panel-1"]/div[1]/div/div[2]/div/div/div[2]/div/div/div/div/div/div/div/div/div/div/input').set_input_files(file_name)

        try:
            time.sleep(60)
        except KeyboardInterrupt as e:
            print("開始發布 ...")

        console.print(f"發布中 ...")

        publish_btn = page.get_by_role("button", name="發布", exact=True)
        schedule_btn = page.get_by_role("button", name="排程", exact=True)  
        publish_btn.or_(schedule_btn).click()

        console.print(f"確認 ...")
        confirm_schedule_btn = page.get_by_role("button", name="確認", exact=True)   # 確認
        confirm_schedule_btn.click()
        console.print(f"完成")
        time.sleep(60)

    console.print(f"[bold green]完成!![/bold green]，檔案名稱：{file_name}，標題：{title}，描述：{discribe}，發布日期：{pub_date}")


    

        
def main(title: str, discribe : str):
    console.print(Rule("[bold cyan]Podcast 上傳工具[/bold cyan]", style="cyan", align="center",))
    title = f"【老K拆新聞】{title}"
    start(title, discribe=discribe)

if __name__ == "__main__":
    main()