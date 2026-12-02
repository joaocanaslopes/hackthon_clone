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


def _app_instalado(monkeypatch, tmp_path):
    import sys

    pasta_app, appdata = tmp_path / "EucaNutri", tmp_path / "Roaming"
    pasta_app.mkdir()
    monkeypatch.setattr(sys, "frozen", True, raising=False)
    monkeypatch.setattr(sys, "executable", str(pasta_app / "EucaNutri.exe"))
    monkeypatch.setenv("APPDATA", str(appdata))
    return pasta_app, appdata


def _escrever(caminho, url):
    caminho.parent.mkdir(parents=True, exist_ok=True)
    caminho.write_text(json.dumps({"supabase_url": url, "chave_publica": "pk"}), encoding="utf-8")


def test_config_ao_lado_do_executavel(monkeypatch, tmp_path):
    pasta_app, _ = _app_instalado(monkeypatch, tmp_path)
    _escrever(pasta_app / "config.json", "https://ao-lado.supabase.co")
    assert carregar_config().supabase_url == "https://ao-lado.supabase.co"


def test_config_ao_lado_do_executavel_tem_prioridade(monkeypatch, tmp_path):
    pasta_app, appdata = _app_instalado(monkeypatch, tmp_path)
    _escrever(pasta_app / "config.json", "https://ao-lado.supabase.co")
    _escrever(appdata / "EucaNutri" / "config.json", "https://appdata.supabase.co")
    assert carregar_config().supabase_url == "https://ao-lado.supabase.co"


def test_sem_config_ao_lado_usa_appdata(monkeypatch, tmp_path):
    _, appdata = _app_instalado(monkeypatch, tmp_path)
    _escrever(appdata / "EucaNutri" / "config.json", "https://appdata.supabase.co")
    assert carregar_config().supabase_url == "https://appdata.supabase.co"


def test_mensagem_lista_os_dois_sitios(monkeypatch, tmp_path):
    pasta_app, appdata = _app_instalado(monkeypatch, tmp_path)
    with pytest.raises(ConfigEmFalta) as erro:
        carregar_config()
    assert str(pasta_app / "config.json") in str(erro.value)
    assert str(appdata / "EucaNutri" / "config.json") in str(erro.value)
