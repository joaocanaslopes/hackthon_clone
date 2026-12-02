"""App configuration and local folders."""
import json
import os
from dataclasses import dataclass
from pathlib import Path


class ConfigEmFalta(Exception):
    """The config file does not exist yet."""


@dataclass(frozen=True)
class Config:
    supabase_url: str
    chave_publica: str  # publishable key only, never a secret/service key


def caminho_config() -> Path:
    return Path(os.environ.get("APPDATA", Path.home())) / "EucaNutri" / "config.json"


def carregar_config(caminho: Path | None = None) -> Config:
    caminho = caminho or caminho_config()
    if not caminho.exists():
        raise ConfigEmFalta(str(caminho))
    dados = json.loads(caminho.read_text(encoding="utf-8"))
    return Config(dados["supabase_url"].rstrip("/"), dados["chave_publica"])


def pasta_dados() -> Path:
    pasta = Path(os.environ.get("LOCALAPPDATA", Path.home())) / "EucaNutri"
    pasta.mkdir(parents=True, exist_ok=True)
    return pasta
