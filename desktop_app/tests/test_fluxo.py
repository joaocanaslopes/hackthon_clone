"""End-to-end flow on the assembled window, with fake network and session."""
from PySide6.QtCore import Qt

from eucanutri_app.__main__ import montar
from eucanutri_app.config import Config
from eucanutri_app.dados.armazenamento import Armazenamento
from tests.fakes import SESSAO, ClienteFalso
from tests.test_orquestrar import GuardaFalsa
from tests.test_talhao import _arm


class ClassificadorFalso:
    def classificar(self, caminho):
        return {"B": 0.1, "K": 0.1, "N": 0.6, "P": 0.1, "normal": 0.05, "não nutricional": 0.05}


def test_nova_visita_do_talhao_ate_a_lista(qtbot, tmp_path):
    arm = _arm(tmp_path)
    janela = montar(Config("https://x.supabase.co", "pk"), arm, ClienteFalso(), GuardaFalsa(SESSAO),
                    tmp_path / "fotos", ClassificadorFalso(), com_mapa=False, verificar_rede=False)
    qtbot.addWidget(janela)
    talhoes, visita, visitas = janela.ecras["Talhões"], janela.ecras["Nova visita"], janela.ecras["Visitas"]

    talhoes.selecionar("p1")
    qtbot.mouseClick(talhoes.botao_nova_visita, Qt.LeftButton)
    assert janela.pilha.currentWidget() is visita
    assert visita.campos["responsavel_registo"].text() == "Ana"

    qtbot.mouseClick(visita.botao_concluir, Qt.LeftButton)
    assert janela.pilha.currentWidget() is visitas
    assert visitas.lista.count() == 1 and "pendente" in visitas.lista.item(0).text()
    assert janela.rotulo_estado.text().endswith("1 por enviar")
    assert len(arm.visitas("pendente")) == 1
