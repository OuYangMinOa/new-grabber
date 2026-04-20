from pathlib import Path

import config
from rich.console import Console

console = Console()


def save(date_str: str, content: dict[str, str], laok_analysis: str) -> Path:
    output_dir = Path(config.output_dir) / date_str
    output_dir.mkdir(parents=True, exist_ok=True)

    file_map = {
        "title.txt": content.get("title", ""),
        "introduction.txt": content.get("introduction", ""),
        "news.txt": content.get("script", ""),
        "description.txt": content.get("description", ""),
        "laok_analysis.txt": laok_analysis,
    }

    for filename, text in file_map.items():
        path = output_dir / filename
        path.write_text(text, encoding="utf-8")
        console.print(f"  [green]✓[/green] {path}")

    return output_dir
