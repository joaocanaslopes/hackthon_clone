"""End-to-end flows on the assembled window, with fake network and session."""
from PIL import Image
from PySide6.QtCore import Qt

from eucanutri_app.__main__ import montar
from eucanutri_app.config import Config
from tests.fakes import SESSAO, ClienteFalso
from tests.test_orquestrar import GuardaFalsa
from tests.test_talhao import _arm


class ClassificadorFalso:
    def classificar(self, caminho):
        return {"B": 0.1, "K": 0.1, "N": 0.6, "P": 0.1, "normal": 0.05, "não nutricional": 0.05}


def _janela(qtbot, tmp_path):
    arm = _arm(tmp_path)
    janela = montar(Config("https://x.supabase.co", "pk"), arm, ClienteFalso(), GuardaFalsa(SESSAO),
                    tmp_path / "fotos", ClassificadorFalso(), com_mapa=False, verificar_rede=False,
                    com_localizacao=False)
    qtbot.addWidget(janela)
    return janela, arm




def test_navegacao_da_barra_lateral(qtbot, tmp_path):
    janela, _ = _janela(qtbot, tmp_path)
    rotulos = [janela.navegacao.item(i).text() for i in range(janela.navegacao.count())]
    assert rotulos == ["Início", "Talhões", "Analisar foto", "Visitas", "Relatórios", "Sincronização"]
    assert janela.ecra_atual() == "Início"


def test_da_pagina_inicial_ate_a_visita_concluida(qtbot, tmp_path):
    janela, arm = _janela(qtbot, tmp_path)
    inicio = janela.ecras["Início"]
    qtbot.mouseClick(inicio.cartoes["p1"], Qt.LeftButton)
    assert janela.ecra_atual() == "Talhão"
    talhao = janela.ecras["Talhão"]
    assert "Água de Prata" in talhao.titulo.text()

    qtbot.mouseClick(talhao.botao_nova_visita, Qt.LeftButton)
    assert janela.ecra_atual() == "Nova visita"
    visita = janela.ecras["Nova visita"]
    assert visita.campos["responsavel_registo"].text() == "Ana"

    qtbot.mouseClick(visita.botao_concluir, Qt.LeftButton)
    assert janela.ecra_atual() == "Visitas"
    assert janela.ecras["Visitas"].lista.count() == 1
    assert janela.rotulo_estado.text().endswith("1 por enviar")


def test_voltar_do_talhao_regressa_ao_ecra_de_onde_veio(qtbot, tmp_path):
    janela, _ = _janela(qtbot, tmp_path)
    janela.mostrar_ecra("Talhões")
    lista = janela.ecras["Talhões"].lista
    lista.itemClicked.emit(lista.item(0))
    assert janela.ecra_atual() == "Talhão"
    qtbot.mouseClick(janela.ecras["Talhão"].botao_voltar, Qt.LeftButton)
    assert janela.ecra_atual() == "Talhões"


def test_analisar_foto_e_guardar_numa_visita(qtbot, tmp_path):
    janela, arm = _janela(qtbot, tmp_path)
    imagem = tmp_path / "folha.jpg"
    Image.new("RGB", (40, 30), (80, 120, 60)).save(imagem)
    foto = janela.ecras["Analisar foto"]
    foto.escolher_talhao("p2")
    foto.analisar(imagem)
    qtbot.waitUntil(foto.botao_guardar.isEnabled, timeout=5000)
    qtbot.mouseClick(foto.botao_guardar, Qt.LeftButton)

    assert janela.ecra_atual() == "Nova visita"
    [visita] = arm.visitas()
    assert visita["id_parcela"] == "p2" and visita["_imagem"]["N"] == 0.6
    assert len(arm.fotos_da_visita(visita["id_visita_verif_carencia"])) == 1


def test_analisar_foto_a_partir_do_talhao_ja_escolhe_o_talhao(qtbot, tmp_path):
    janela, _ = _janela(qtbot, tmp_path)
    janela.ecras["Talhão"].abrir("p2")
    janela.mostrar_ecra("Talhão")
    qtbot.mouseClick(janela.ecras["Talhão"].botao_foto, Qt.LeftButton)
    assert janela.ecra_atual() == "Analisar foto"
    assert janela.ecras["Analisar foto"].talhao.currentData() == "p2"


def test_visita_concluida_aparece_nos_relatorios_e_no_contador(qtbot, tmp_path):
    from eucanutri_app.ui.janela_principal import CONTADOR

    janela, _ = _janela(qtbot, tmp_path)
    qtbot.mouseClick(janela.ecras["Início"].cartoes["p1"], Qt.LeftButton)
    qtbot.mouseClick(janela.ecras["Talhão"].botao_nova_visita, Qt.LeftButton)
    qtbot.mouseClick(janela.ecras["Nova visita"].botao_concluir, Qt.LeftButton)
    linha_sync = [janela.navegacao.item(i).text() for i in range(janela.navegacao.count())].index("Sincronização")
    assert janela.navegacao.item(linha_sync).data(CONTADOR) == 1

    visitas = janela.ecras["Visitas"]
    visitas.lista.setCurrentRow(0)
    qtbot.mouseClick(visitas.botao_abrir, Qt.LeftButton)
    assert janela.ecra_atual() == "Relatórios"
    relatorios = janela.ecras["Relatórios"]
    assert "Água de Prata" in relatorios.visita.currentText()
    assert "PARA CONFIRMAÇÃO NO TERRENO" in relatorios.vista.toPlainText()
    assert relatorios.exportar_pdf(tmp_path / "r.pdf").exists()
