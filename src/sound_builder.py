import asyncio
import os
import re
from glob import glob
from typing import List

import config
import edge_tts
from ffmpeg_normalize import FFmpegNormalize
from pydub import AudioSegment

from rich.console import Console
from rich.rule import Rule

console = Console()

def get_se_name():
    return f"sounds/s1e{get_next_index()}.mp3"
        
def get_next_index():
    start_index = 1
    while True:
        this_file1 = f"sounds/s1e{start_index}.mp3"
        this_file2 = f"sounds/s1E{start_index}.mp3"
        if os.path.exists(this_file1) or os.path.exists(this_file2) :
            start_index += 1
            continue
        else:
            return start_index

def remove_parentheses_regex(text: str) -> str:
    """
    移除文字中的括號及其內容，包含中文括號。
    """
    return re.sub(r'\(.*?\)|\（.*?\）|\$.*?\$', '', text)

def split_text(text: str, max_len: int = 1800) -> List[str]:
    """
    把長文字拆成多段，盡量在換行處或空白處切，
    避免超過 edge-tts 可接受的字數。
    """
    text  = text.replace("**", "")  # 去掉可能的粗體標記
    text  = remove_parentheses_regex(text)  # 去掉括號及其內容
    console.print(f"[cyan]口說稿內容長度：{len(text)} 字[/cyan]")
    lines = [line.strip() for line in text.splitlines()]
    lines = [l for l in lines if l]  # 去掉空行
    segments = []
    current = ""
    for line in lines:
        if len(current) + len(line) + 1 > max_len:
            if current:
                segments.append(current)
            current = line
        else:
            current = (current + " " + line) if current else line
    if current:
        segments.append(current)
    return segments

async def tts_segment(text: str, index: int, out_dir: str = "segments", ) -> str:
    """
    用 edge-tts 把一段文字轉成 mp3 檔，回傳檔名。
    """
    os.makedirs(out_dir, exist_ok=True)
    file_path = os.path.join(out_dir, f"segment_{index:03}.mp3")
    communicate = edge_tts.Communicate(
        text   = text,
        voice  = config.voice_name,
        rate   = config.rate,
        pitch  = config.pitch,
        volume = config.volume,
    )
    await communicate.save(file_path)
    console.print(f"[green]✓[/green] TTS Segment {index} done -> {file_path}")
    # print(f"[TTS] Segment {index} done -> {file_path}")
    return file_path

def concat_audio(files: List[str], output_file: str = "podcast_final.mp3") -> None:
    """
    使用 pydub 將多個 mp3 檔拚接成一個。
    """
    if not files:
        raise ValueError("沒有任何音檔可以拚接。")

    combined = AudioSegment.empty()
    for f in files:
        segment = AudioSegment.from_file(f, format="mp3", bitrate="192k")
        combined += segment

    combined.export(output_file, format="mp3")
    # print(f"[MERGE] All segments merged -> {output_file}")
    console.print(f"[green]✓[/green] All segments merged -> {output_file}")
    return output_file

def normalize_to_lufs(input_file: str, output_file: str, target_lufs: float = -16.0):
    """
    使用 ffmpeg-normalize 將音檔標準化到指定的 LUFS。
    """
    # print(f"[NORM] Normalizing to {target_lufs} LUFS...")
    console.print(Rule(f"[bold]Final Step[/bold] Normalizing to [cyan]{target_lufs} LUFS[/cyan]"))
    
    normalization = FFmpegNormalize(
        target_level          = target_lufs,    # 目標響度 (Podcast 通常是 -16 或 -19)
        print_stats           = False,          # 是否印出詳細數據
        sample_rate           = 44100,          # 統一取樣率
        true_peak             = -1.0,           # 真峰值 (True Peak) 限制，防止爆音，通常設 -1.0 或 -2.0
        loudness_range_target = 7.0,
        audio_codec           = "libmp3lame",   # 指定輸出為 MP3 編碼
        # extra_output_options 參數用來強制設定 Bitrate 為 320k
        extra_output_options=["-b:a", "192k"]
    )
    # 執行轉換
    # audio_codec="libmp3lame" 指定輸出 mp3 編碼器
    # audio_bitrate="320k" 指定 320k 高音質
    normalization.add_media_file(input_file, output_file)
    normalization.run_normalization()
    console.print(f"[green]✓[/green] Final Normalized Audio -> {output_file}")

async def build_podcast(script_path: str = "script.txt") -> str:

    console.print(Rule("[bold cyan]Podcast 生成器[/bold cyan]", style="cyan", align="center",))

    with console.status("正在處理口說稿，請稍候...", spinner="dots"):
        # 1. 讀取 script.txt
        os.makedirs("segments_text", exist_ok=True)
        with open(script_path, "r", encoding="utf-8") as f:
            full_text = f.read()
        # 2. 切成多段
        segments = split_text(full_text, max_len=1800)
        console.print(f"[INFO] Total segments: {len(segments)}")

    # 3. 逐段 TTS
    with console.status("正在合成語音，請稍候...", spinner="dots"):
        audio_files = []
        for i, seg in enumerate(segments):
            open(f"segments_text/segment_{i:03}.txt", "w", encoding="utf-8").write(seg)
            file_path = await tts_segment(seg, i)
            audio_files.append(file_path)

    # # 4. 拚接成一支完整 podcast 音檔
    with console.status("正在合成最終音檔，請稍候...", spinner="dots"):
        raw_wav = concat_audio(audio_files, output_file="sounds/temp_merged.mp3")
        final_mp3 = get_se_name()
        normalize_to_lufs(raw_wav, final_mp3, target_lufs=-16.0)

    console.print(f"[bold green]完成！[/bold green] 最終音檔：{final_mp3}")