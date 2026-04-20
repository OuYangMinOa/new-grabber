from pathlib import Path

import yaml

_raw: dict = yaml.safe_load((Path(__file__).parent / "config.yaml").read_text(encoding="utf-8"))

# model
model_name: str = _raw["model"]["name"]
max_output_tokens: int = _raw["model"]["max_output_tokens"]

# search
lookback_days: int = _raw["search"]["lookback_days"]
max_evidence_queries: int = _raw["search"]["max_evidence_queries"]
max_suspicious_queries: int = _raw["search"]["max_suspicious_queries"]

# temperature
temp_fetch_news: float = _raw["temperature"]["fetch_news"]
temp_evidence_needs: float = _raw["temperature"]["evidence_needs"]
temp_fetch_evidence: float = _raw["temperature"]["fetch_evidence"]
temp_laok_analyze: float = _raw["temperature"]["laok_analyze"]
temp_laok_investigate: float = _raw["temperature"]["laok_investigate"]
temp_writer: float = _raw["temperature"]["writer"]

# script
word_count_min: int = _raw["script"]["word_count_min"]
word_count_max: int = _raw["script"]["word_count_max"]

# output
output_dir: str = _raw["output"]["dir"]


# voice 
voice_name: str = _raw["voice"]["name"]
rate: float = _raw["voice"]["rate"]
pitch: float = _raw["voice"]["pitch"]
volume: float = _raw["voice"]["volume"]