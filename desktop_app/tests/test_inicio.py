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
