from PySide6.QtCore import Qt

from eucanutri_app.dados.armazenamento import Armazenamento
from eucanutri_app.ui.ecra_talhoes import EcraTalhoes
from tests.test_talhao import _arm


def _ecra(qtbot, arm, chamadas=None):
    ecra = EcraTalhoes(arm, ao_nova_visita=(chamadas.append if chamadas is not None else lambda _: None), com_mapa=False)
    qtbot.addWidget(ecra)
    return ecra


def test_lista_filtra_ao_escrever(qtbot, tmp_path):
    ecra = _ecra(qtbot, _arm(tmp_path))
    assert ecra.lista.count() == 2
    qtbot.keyClicks(ecra.procura, "cafede")
    assert ecra.lista.count() == 1
    assert "CAFEDE" in ecra.lista.item(0).text()


def test_cartao_folha_mostra_sem_dados(qtbot, tmp_path):
    ecra = _ecra(qtbot, _arm(tmp_path))
    ecra.selecionar("p2")
    assert "sem dados" in ecra.cartao_folha.texto()
    ecra.selecionar("p1")
    assert "Baixa" in ecra.cartao_folha.texto()


def test_botao_nova_visita_chama_callback(qtbot, tmp_path):
    chamadas = []
    ecra = _ecra(qtbot, _arm(tmp_path), chamadas)
    ecra.selecionar("p1")
    qtbot.mouseClick(ecra.botao_nova_visita, Qt.LeftButton)
    assert chamadas == ["p1"]


def test_sem_talhoes_mostra_mensagem(qtbot, tmp_path):
    ecra = _ecra(qtbot, Armazenamento(tmp_path / "vazio.db"))
    assert ecra.lista.count() == 0
    assert not ecra.botao_nova_visita.isEnabled()
