import os
import sys

import config
from google import genai
from google.genai import types
from rich.console import Console

console = Console()

SEARCH_TOOL = [types.Tool(google_search=types.GoogleSearch())]


def get_client() -> genai.Client:
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        console.print("[bold red]錯誤：找不到 GEMINI_API_KEY，請在 .env 檔案中設定。[/bold red]")
        sys.exit(1)
    return genai.Client(api_key=api_key)


def generate(client: genai.Client, prompt: str, *, use_search: bool = False, temperature: float = 0.4) -> str:
    gen_config = types.GenerateContentConfig(
        temperature=temperature,
        max_output_tokens=config.max_output_tokens,
        tools=SEARCH_TOOL if use_search else None,
    )
    response = client.models.generate_content(
        model=config.model_name,
        contents=prompt,
        config=gen_config,
    )
    return response.text.strip()
