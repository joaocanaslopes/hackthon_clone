from eucanutri_app.dominio.meus_talhoes import alternar_favorito, favoritos, talhao_onde_estou, talhoes_do_tecnico
from eucanutri_app.sync.descarregar import TABELAS_LEITURA
from tests.test_talhao import _arm


def _ids(inicio):
    return [p["id_parcela"] for p in inicio.talhoes]


def test_sem_atribuidos_nem_marcados_mostra_todos(tmp_path):
    inicio = talhoes_do_tecnico(_arm(tmp_path))
    assert inicio.todos
    assert sorted(_ids(inicio)) == ["p1", "p2"]


def test_atribuidos_pela_empresa_vem_primeiro(tmp_path):
    arm = _arm(tmp_path)
    arm.substituir_tabela("tecnicos_talhoes", [{"user_id": "u1", "id_parcela": "p2"}], "id_parcela")
    alternar_favorito(arm, "p1")
    inicio = talhoes_do_tecnico(arm)
    assert not inicio.todos
    assert _ids(inicio) == ["p2", "p1"]
    assert inicio.atribuidos == {"p2"}


def test_marcado_e_atribuido_nao_repete(tmp_path):
    arm = _arm(tmp_path)
    arm.substituir_tabela("tecnicos_talhoes", [{"user_id": "u1", "id_parcela": "p1"}], "id_parcela")
    alternar_favorito(arm, "p1")
    assert _ids(talhoes_do_tecnico(arm)) == ["p1"]


def test_alternar_favorito(tmp_path):
    arm = _arm(tmp_path)
    assert alternar_favorito(arm, "p2") is True
    assert favoritos(arm) == {"p2"}
    assert alternar_favorito(arm, "p2") is False
    assert favoritos(arm) == set()


def test_atribuicao_a_talhao_que_ja_nao_existe_e_ignorada(tmp_path):
    arm = _arm(tmp_path)
    arm.substituir_tabela("tecnicos_talhoes", [{"user_id": "u1", "id_parcela": "apagado"}], "id_parcela")
    inicio = talhoes_do_tecnico(arm)
    assert inicio.todos and "apagado" not in _ids(inicio)


def test_talhao_onde_estou_so_quando_dentro(tmp_path):
    arm = _arm(tmp_path)
    assert talhao_onde_estou(arm, 39.805, -7.495)["id_parcela"] == "p2"
    assert talhao_onde_estou(arm, 38.0, -8.5) is None


def test_atribuicoes_sao_descarregadas():
    assert TABELAS_LEITURA["tecnicos_talhoes"] == "id_parcela"
