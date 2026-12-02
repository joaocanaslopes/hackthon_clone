from PySide6.QtWidgets import QLabel

from eucanutri_app.ui.janela_principal import JanelaPrincipal

ECRAS = ["Talhões", "Nova visita", "Visitas", "Sincronização"]


def _janela(qtbot):
    janela = JanelaPrincipal()
    qtbot.addWidget(janela)
    widgets = {}
    for nome in ECRAS:
        widgets[nome] = QLabel(nome)
        janela.adicionar_ecra(nome, widgets[nome])
    return janela, widgets


def test_navegacao_tem_quatro_entradas(qtbot):
    janela, widgets = _janela(qtbot)
    rotulos = [janela.navegacao.item(i).text() for i in range(janela.navegacao.count())]
    assert rotulos == ECRAS
    janela.mostrar_ecra("Visitas")
    assert janela.pilha.currentWidget() is widgets["Visitas"]


def test_estado_mostra_offline_e_pendentes(qtbot):
    janela, _ = _janela(qtbot)
    janela.definir_estado(False, 2)
    assert janela.rotulo_estado.text() == "Offline · 2 por enviar"
