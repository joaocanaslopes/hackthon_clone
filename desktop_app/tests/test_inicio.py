from PySide6.QtCore import Qt

from eucanutri_app.dominio.meus_talhoes import alternar_favorito, favoritos
from eucanutri_app.ui.inicio import EcraInicio
from tests.test_talhao import _arm


def _ecra(qtbot, arm, abertos=None):
    ecra = EcraInicio(arm, ao_abrir=(abertos.append if abertos is not None else lambda _: None))
    qtbot.addWidget(ecra)
    return ecra


def test_sem_atribuicoes_mostra_todos_com_aviso(qtbot, tmp_path):
    ecra = _ecra(qtbot, _arm(tmp_path))
    assert set(ecra.cartoes) == {"p1", "p2"}
    assert not ecra.aviso_todos.isHidden()


def test_com_marcados_mostra_so_esses(qtbot, tmp_path):
    arm = _arm(tmp_path)
    alternar_favorito(arm, "p2")
    ecra = _ecra(qtbot, arm)
    assert list(ecra.cartoes) == ["p2"]
    assert ecra.aviso_todos.isHidden()


def test_cartao_mostra_carencias(qtbot, tmp_path):
    ecra = _ecra(qtbot, _arm(tmp_path))
    texto = ecra.cartoes["p1"].texto()
    assert "N" in texto and "Baixa" in texto and "Muito baixa" in texto


def test_clicar_no_cartao_abre_o_talhao(qtbot, tmp_path):
    abertos = []
    ecra = _ecra(qtbot, _arm(tmp_path), abertos)
    qtbot.mouseClick(ecra.cartoes["p2"], Qt.LeftButton)
    assert abertos == ["p2"]


def test_estrela_no_cartao_marca_o_talhao(qtbot, tmp_path):
    arm = _arm(tmp_path)
    ecra = _ecra(qtbot, arm)
    qtbot.mouseClick(ecra.cartoes["p1"].botao_estrela, Qt.LeftButton)
    assert favoritos(arm) == {"p1"}


def test_posicao_dentro_de_um_talhao_destaca_o(qtbot, tmp_path):
    ecra = _ecra(qtbot, _arm(tmp_path))
    ecra.definir_posicao(39.805, -7.495)
    assert ecra.destaque is not None and ecra.destaque.id_parcela == "p2"
    assert "Está aqui" in ecra.destaque.texto()
    ecra.definir_posicao(38.0, -8.5)
    assert ecra.destaque is None


def test_procurar_filtra_cartoes(qtbot, tmp_path):
    ecra = _ecra(qtbot, _arm(tmp_path))
    qtbot.keyClicks(ecra.procura, "cafede")
    visiveis = [i for i, c in ecra.cartoes.items() if not c.isHidden()]
    assert visiveis == ["p2"]


def test_talhoes_em_carencia_aparecem_primeiro(qtbot, tmp_path):
    ecra = _ecra(qtbot, _arm(tmp_path))
    ordem = list(ecra.cartoes.values())
    grupos = [c.categoria for c in ordem]
    assert grupos == sorted(grupos, key=["carencia", "sem_carencia", "sem_analise"].index)


def test_filtro_por_categoria_esconde_os_outros(qtbot, tmp_path):
    ecra = _ecra(qtbot, _arm(tmp_path))
    categoria = ecra.cartoes["p1"].categoria
    ecra.filtros[categoria].click()
    assert all(c.isHidden() == (c.categoria != categoria) for c in ecra.cartoes.values())
    ecra.filtros[None].click()
    assert not any(c.isHidden() for c in ecra.cartoes.values())


def test_procura_sem_resultados_explica(qtbot, tmp_path):
    ecra = _ecra(qtbot, _arm(tmp_path))
    qtbot.keyClicks(ecra.procura, "nada-disto")
    assert not ecra.vazio.isHidden()


def test_enter_no_cartao_abre_o_talhao(qtbot, tmp_path):
    abertos = []
    ecra = _ecra(qtbot, _arm(tmp_path), abertos)
    qtbot.keyClick(ecra.cartoes["p1"], Qt.Key_Return)
    assert abertos == ["p1"]


def test_cartao_mostra_celulas_de_severidade(qtbot, tmp_path):
    from eucanutri_app.ui.inicio import Severidade

    ecra = _ecra(qtbot, _arm(tmp_path))
    assert ecra.cartoes["p1"].findChild(Severidade) is not None


def test_avisos_fechados_ficam_fechados(qtbot, tmp_path):
    arm = _arm(tmp_path)
    ecra = _ecra(qtbot, arm)
    ecra.legenda.fechar()
    ecra.aviso_todos.fechar()
    outro = _ecra(qtbot, arm)
    assert outro.legenda.isHidden() and outro.aviso_todos.isHidden()


def test_localizacao_indisponivel_avisa(qtbot, tmp_path):
    ecra = _ecra(qtbot, _arm(tmp_path))
    ecra.localizacao_indisponivel()
    assert not ecra.aviso_local.isHidden()
    ecra.definir_posicao(39.805, -7.495)
    assert ecra.aviso_local.isHidden()


def test_nome_da_propriedade_sem_maiusculas():
    from eucanutri_app.ui.inicio import nome_propriedade

    assert nome_propriedade("SENHORA DA RIBEIRA 1") == "Senhora da Ribeira 1"
