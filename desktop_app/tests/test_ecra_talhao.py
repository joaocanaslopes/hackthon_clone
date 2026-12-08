from PySide6.QtCore import Qt

from eucanutri_app.dados.armazenamento import Armazenamento
from eucanutri_app.dominio.meus_talhoes import favoritos
from eucanutri_app.ui.ecra_talhao import EcraTalhao
from eucanutri_app.ui.ecra_talhoes import EcraListaTalhoes
from tests.test_talhao import _arm


def _detalhe(qtbot, arm, chamadas):
    ecra = EcraTalhao(arm, ao_nova_visita=lambda i: chamadas.append(("visita", i)),
                      ao_analisar_foto=lambda i: chamadas.append(("foto", i)),
                      ao_voltar=lambda: chamadas.append(("voltar",)), com_mapa=False)
    qtbot.addWidget(ecra)
    return ecra


def test_detalhe_mostra_talhao_e_sem_dados(qtbot, tmp_path):
    ecra = _detalhe(qtbot, _arm(tmp_path), [])
    ecra.abrir("p1")
    assert "Água de Prata" in ecra.titulo.text()
    assert "Baixa" in ecra.cartao_folha.texto()
    ecra.abrir("p2")
    assert "sem dados" in ecra.cartao_folha.texto()


def test_botoes_do_detalhe(qtbot, tmp_path):
    chamadas = []
    ecra = _detalhe(qtbot, _arm(tmp_path), chamadas)
    ecra.abrir("p1")
    for botao in (ecra.botao_nova_visita, ecra.botao_foto, ecra.botao_voltar):
        qtbot.mouseClick(botao, Qt.LeftButton)
    assert chamadas == [("visita", "p1"), ("foto", "p1"), ("voltar",)]


def test_estrela_do_detalhe(qtbot, tmp_path):
    arm = _arm(tmp_path)
    ecra = _detalhe(qtbot, arm, [])
    ecra.abrir("p2")
    qtbot.mouseClick(ecra.botao_estrela, Qt.LeftButton)
    assert favoritos(arm) == {"p2"} and ecra.botao_estrela.text() == "Meu talhão"


def _lista(qtbot, arm, abertos):
    ecra = EcraListaTalhoes(arm, ao_abrir=abertos.append)
    qtbot.addWidget(ecra)
    return ecra


def test_lista_filtra_ao_escrever(qtbot, tmp_path):
    ecra = _lista(qtbot, _arm(tmp_path), [])
    assert ecra.lista.count() == 2
    qtbot.keyClicks(ecra.procura, "cafede")
    assert ecra.lista.count() == 1 and "Cafede" in ecra.lista.item(0).text()


def test_lista_abre_o_talhao_escolhido(qtbot, tmp_path):
    abertos = []
    ecra = _lista(qtbot, _arm(tmp_path), abertos)
    ecra.lista.setCurrentRow(0)
    ecra.lista.itemActivated.emit(ecra.lista.item(0))
    assert abertos == [ecra.lista.item(0).data(Qt.UserRole)]


def test_lista_vazia_explica(qtbot, tmp_path):
    ecra = _lista(qtbot, Armazenamento(tmp_path / "v.db"), [])
    assert ecra.lista.count() == 0 and "sincronize" in ecra.mensagem.text().lower()
