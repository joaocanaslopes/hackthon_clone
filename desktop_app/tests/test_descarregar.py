from datetime import date

import pytest

from eucanutri_app.dados.armazenamento import Armazenamento
from eucanutri_app.sync.descarregar import TABELAS_LEITURA, atualizar_contexto, contexto_em_cache, descarregar_tudo
from tests.fakes import SESSAO, ClienteFalso


def _tabelas():
    return {t: [{chave: f"{t}-1"}] for t, chave in TABELAS_LEITURA.items()}


def test_descarregar_tudo_preenche_todas_as_tabelas(tmp_path):
    arm = Armazenamento(tmp_path / "t.db")
    contagens = descarregar_tudo(ClienteFalso(_tabelas()), SESSAO, arm)
    assert contagens == {t: 1 for t in TABELAS_LEITURA}
    assert arm.linhas("analises_solo") == [{"id_amostra_solo": "analises_solo-1"}]
    assert arm.meta("ultima_atualizacao") is not None


def test_descarregar_nao_apaga_rascunhos_locais(tmp_path):
    arm = Armazenamento(tmp_path / "t.db")
    arm.guardar_visita({"id_visita_verif_carencia": "local"}, "rascunho")
    descarregar_tudo(ClienteFalso(_tabelas()), SESSAO, arm)
    assert [v["id_visita_verif_carencia"] for v in arm.visitas()] == ["local"]


def test_falha_numa_tabela_nao_corrompe_snapshot_anterior(tmp_path):
    arm = Armazenamento(tmp_path / "t.db")
    descarregar_tudo(ClienteFalso(_tabelas()), SESSAO, arm)
    novo = _tabelas()
    novo["parcelas_talhoes"] = [{"id_parcela": "nova"}]
    cliente = ClienteFalso(novo)
    cliente.falhar[("selecionar", "analises_solo")] = [RuntimeError("rede")]
    with pytest.raises(RuntimeError):
        descarregar_tudo(cliente, SESSAO, arm)
    assert arm.linhas("analises_solo") == [{"id_amostra_solo": "analises_solo-1"}]


def test_contexto_fica_em_cache(tmp_path):
    arm = Armazenamento(tmp_path / "t.db")
    assert contexto_em_cache(arm, "p1") is None
    cliente = ClienteFalso({("rpc", "contexto_parcela"): [{"codigo": "CE01", "estado": "dados_insuficientes"}]})
    linhas = atualizar_contexto(cliente, SESSAO, arm, "p1", date(2026, 12, 1))
    assert linhas == [{"codigo": "CE01", "estado": "dados_insuficientes"}]
    assert cliente.chamadas[-1] == ("rpc", "contexto_parcela", {"id_parcela": "p1", "data_observacao": "2026-12-01"})
    assert contexto_em_cache(arm, "p1") == linhas
