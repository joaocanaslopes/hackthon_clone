import json

import pytest

from eucanutri_app.config import ConfigEmFalta, carregar_config


def test_carregar_config_le_url_e_chave(tmp_path):
    caminho = tmp_path / "config.json"
    caminho.write_text(json.dumps({"supabase_url": "https://x.supabase.co", "chave_publica": "pk_123"}), encoding="utf-8")
    config = carregar_config(caminho)
    assert config.supabase_url == "https://x.supabase.co"
    assert config.chave_publica == "pk_123"


def test_config_em_falta(tmp_path):
    with pytest.raises(ConfigEmFalta):
        carregar_config(tmp_path / "nao_existe.json")
