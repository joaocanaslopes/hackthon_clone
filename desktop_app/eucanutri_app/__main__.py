"""Entry point: python -m eucanutri_app"""
import sys

from PySide6.QtWidgets import QApplication, QLabel, QMessageBox, QProgressDialog

from eucanutri_app.config import ConfigEmFalta, caminho_config, carregar_config, pasta_dados
from eucanutri_app.dados.armazenamento import Armazenamento
from eucanutri_app.sync.cliente import ClienteSupabase
from eucanutri_app.sync.descarregar import TABELAS_LEITURA, descarregar_tudo
from eucanutri_app.sync.sessao import GuardaSessao
from eucanutri_app.ui.ecra_talhoes import EcraTalhoes
from eucanutri_app.ui.janela_principal import JanelaPrincipal
from eucanutri_app.ui.login import DialogoLogin
from eucanutri_app.ui.tema import aplicar_tema


def pedir_login(cliente, guarda, parent=None):
    dialogo = DialogoLogin(cliente, parent)
    dialogo.sessao_obtida.connect(guarda.guardar)
    if dialogo.exec():
        return guarda.carregar()
    return None


def primeira_descarga(cliente, sessao, armazenamento) -> None:
    progresso = QProgressDialog("A descarregar os dados…", None, 0, len(TABELAS_LEITURA))
    progresso.setWindowTitle("EucaNutri")
    progresso.show()
    passo = iter(range(1, len(TABELAS_LEITURA) + 1))

    def avancar(tabela):
        progresso.setLabelText(f"A descarregar {tabela}…")
        progresso.setValue(next(passo))
        QApplication.processEvents()

    try:
        descarregar_tudo(cliente, sessao, armazenamento, avancar)
    except Exception as erro:
        QMessageBox.warning(None, "EucaNutri", f"Não foi possível descarregar os dados: {erro}")
    progresso.close()


def main() -> int:
    app = QApplication(sys.argv)
    aplicar_tema(app)
    try:
        config = carregar_config()
    except ConfigEmFalta:
        QMessageBox.critical(None, "EucaNutri", f"Falta o ficheiro de configuração:\n{caminho_config()}")
        return 1

    armazenamento = Armazenamento(pasta_dados() / "eucanutri.db")
    cliente = ClienteSupabase(config)
    guarda = GuardaSessao()
    sessao = guarda.carregar()
    if sessao is None:
        sessao = pedir_login(cliente, guarda)
        if sessao is None:
            return 0
    if armazenamento.meta("ultima_atualizacao") is None:
        primeira_descarga(cliente, sessao, armazenamento)

    janela = JanelaPrincipal()
    janela.adicionar_ecra("Talhões", EcraTalhoes(armazenamento, ao_nova_visita=lambda _: None))
    for nome in ("Nova visita", "Visitas", "Sincronização"):
        janela.adicionar_ecra(nome, QLabel(f"{nome}: em construção"))
    janela.show()
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
