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
    assert janela.rotulo_estado.text() == "● Offline · 2 por enviar"


def test_ecra_fora_da_navegacao_pode_ser_mostrado(qtbot):
    janela, widgets = _janela(qtbot)
    detalhe = QLabel("detalhe")
    janela.adicionar_ecra("Talhão", detalhe, na_navegacao=False)
    rotulos = [janela.navegacao.item(i).text() for i in range(janela.navegacao.count())]
    assert "Talhão" not in rotulos
    janela.mostrar_ecra("Talhão")
    assert janela.pilha.currentWidget() is detalhe
    janela.mostrar_ecra("Visitas")
    assert janela.pilha.currentWidget() is widgets["Visitas"]
    janela.navegacao.setCurrentRow(0)
    assert janela.pilha.currentWidget() is widgets["Talhões"]


def test_tema_poe_o_icone_do_eucanutri(qtbot):
    from PySide6.QtWidgets import QApplication

    from eucanutri_app.ui.tema import aplicar_tema

    aplicar_tema(QApplication.instance())
    icone = QApplication.instance().windowIcon()
    assert not icone.isNull() and icone.availableSizes()


def test_mostra_a_data_dos_dados(qtbot):
    janela = JanelaPrincipal()
    qtbot.addWidget(janela)
    janela.definir_ultima_atualizacao("2026-12-02T22:41:00+00:00")
    assert janela.rotulo_dados.text().startswith("Dados de 02/12") or janela.rotulo_dados.text().startswith("Dados de 03/12")


def test_perfil_mostra_iniciais_e_nome(qtbot):
    from eucanutri_app.ui.janela_principal import iniciais

    assert iniciais("Marta Fernandes") == "MF"
    assert iniciais("ana.silva@raiz.pt") == "AN"
    janela = JanelaPrincipal()
    qtbot.addWidget(janela)
    assert janela.perfil.isHidden()
    janela.definir_utilizador("Marta Fernandes")
    assert not janela.perfil.isHidden()
    assert janela.perfil.disco.text() == "MF" and janela.perfil.nome.text() == "Marta Fernandes"
