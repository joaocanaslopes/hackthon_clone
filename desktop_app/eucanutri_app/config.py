"""App configuration and local folders."""
import json
import os
import sys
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


def caminhos_config() -> list[Path]:
    """Where the config is looked for, in order: next to EucaNutri.exe (a ready-to-hand-out folder), then AppData."""
    caminhos = [caminho_config()]
    if getattr(sys, "frozen", False):
        caminhos.insert(0, Path(sys.executable).parent / "config.json")
    return caminhos


def carregar_config(caminho: Path | None = None) -> Config:
    candidatos = [caminho] if caminho else caminhos_config()
    caminho = next((c for c in candidatos if c.exists()), None)
    if caminho is None:
        raise ConfigEmFalta("\n".join(str(c) for c in candidatos))
    dados = json.loads(caminho.read_text(encoding="utf-8"))
    return Config(dados["supabase_url"].rstrip("/"), dados["chave_publica"])


def pasta_dados() -> Path:
    pasta = Path(os.environ.get("LOCALAPPDATA", Path.home())) / "EucaNutri"
    pasta.mkdir(parents=True, exist_ok=True)
    return pasta
