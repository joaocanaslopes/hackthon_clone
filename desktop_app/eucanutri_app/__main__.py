"""Entry point: python -m eucanutri_app"""
import sys

import httpx
from PySide6.QtCore import QObject, QRunnable, QThreadPool, QTimer, Signal, Slot
from PySide6.QtWidgets import QApplication, QMessageBox, QProgressDialog

from eucanutri_app.chave.motor import motor_atual
from eucanutri_app.classificador.modelo import Classificador, caminho_pesos_padrao
from eucanutri_app.config import ConfigEmFalta, carregar_config, pasta_dados
from eucanutri_app.dados.armazenamento import Armazenamento
from eucanutri_app.dominio.fotos import nova_visita
from eucanutri_app.sync.cliente import ClienteSupabase
from eucanutri_app.sync.descarregar import TABELAS_LEITURA, descarregar_tudo
from eucanutri_app.sync.orquestrar import sincronizar
from eucanutri_app.sync.sessao import GuardaSessao
from eucanutri_app.ui.ecra_sincronizacao import EcraSincronizacao
from eucanutri_app.ui.ecra_talhoes import EcraTalhoes
from eucanutri_app.ui.ecra_visita import EcraVisita
from eucanutri_app.ui.ecra_visitas import EcraVisitas
from eucanutri_app.ui.janela_principal import JanelaPrincipal
from eucanutri_app.ui.login import DialogoLogin
from eucanutri_app.ui.tema import aplicar_tema

INTERVALO_REDE_MS = 60_000


def pedir_login(cliente, guarda, parent=None):
    dialogo = DialogoLogin(cliente, parent)
    dialogo.sessao_obtida.connect(guarda.guardar)
    return guarda.carregar() if dialogo.exec() else None


def primeira_descarga(cliente, sessao, armazenamento) -> None:
    progresso = QProgressDialog("A descarregar os dados…", None, 0, len(TABELAS_LEITURA))
    progresso.setWindowTitle("EucaNutri")
    progresso.show()
    passos = iter(range(1, len(TABELAS_LEITURA) + 1))

    def avancar(tabela):
        progresso.setLabelText(f"A descarregar {tabela}…")
        progresso.setValue(next(passos))
        QApplication.processEvents()

    try:
        descarregar_tudo(cliente, sessao, armazenamento, avancar)
    except Exception as erro:
        QMessageBox.warning(None, "EucaNutri", f"Não foi possível descarregar os dados: {erro}")
    progresso.close()


class _SinaisRede(QObject):
    resultado = Signal(bool)


class _VerificarRede(QRunnable):
    def __init__(self, config):
        super().__init__()
        self.sinais = _SinaisRede()
        self._config = config

    def run(self):
        try:
            httpx.get(f"{self._config.supabase_url}/auth/v1/health", headers={"apikey": self._config.chave_publica}, timeout=4)
            self.sinais.resultado.emit(True)
        except httpx.HTTPError:
            self.sinais.resultado.emit(False)


class _MonitorRede(QObject):
    """Lives on the GUI thread, so the worker's result is delivered there (queued connection)."""

    def __init__(self, janela, config, estado: dict, armazenamento):
        super().__init__(janela)
        self._janela, self._config, self._estado, self._arm = janela, config, estado, armazenamento
        self._tarefas = []

    def verificar(self) -> None:
        tarefa = _VerificarRede(self._config)
        tarefa.sinais.resultado.connect(self.recebido)
        self._tarefas.append(tarefa)
        QThreadPool.globalInstance().start(tarefa)

    @Slot(bool)
    def recebido(self, online: bool) -> None:
        self._estado["online"] = online
        self._janela.definir_estado(online, len(self._arm.visitas("pendente")))
        self._tarefas = self._tarefas[-5:]


def montar(config, armazenamento, cliente, guarda, pasta_fotos, classificador,
           com_mapa: bool = True, verificar_rede: bool = True) -> JanelaPrincipal:
    estado = {"online": True}
    janela = JanelaPrincipal()
    motor = motor_atual()
    ecra_visita = EcraVisita(armazenamento, classificador, motor, pasta_fotos=pasta_fotos)

    def editar(id_visita: str) -> None:
        ecra_visita.abrir(id_visita)
        janela.mostrar_ecra("Nova visita")

    def comecar_visita(id_parcela: str) -> None:
        parcela = next(iter(armazenamento.linhas("parcelas_talhoes", id_parcela=id_parcela)), {})
        atual = guarda.carregar()
        visita = nova_visita(id_parcela, parcela, atual.nome if atual else "")
        armazenamento.guardar_visita(visita, "rascunho")
        editar(visita["id_visita_verif_carencia"])

    ecra_talhoes = EcraTalhoes(armazenamento, ao_nova_visita=comecar_visita, com_mapa=com_mapa,
                               online=lambda: estado["online"])
    ecra_visitas = EcraVisitas(armazenamento, motor, ao_editar=editar)
    ecra_sync = EcraSincronizacao(armazenamento, sincronizar=lambda: sincronizar(cliente, guarda, armazenamento),
                                  ao_sessao_expirada=lambda: pedir_login(cliente, guarda, janela))

    def atualizar_tudo() -> None:
        ecra_talhoes.atualizar()
        ecra_visitas.atualizar()
        ecra_sync.atualizar()
        janela.definir_estado(estado["online"], len(armazenamento.visitas("pendente")))

    def visita_concluida(_id: str) -> None:
        atualizar_tudo()
        janela.mostrar_ecra("Visitas")

    ecra_visita.concluida.connect(visita_concluida)
    ecra_sync.sincronizado.connect(atualizar_tudo)
    janela.adicionar_ecra("Talhões", ecra_talhoes)
    janela.adicionar_ecra("Nova visita", ecra_visita)
    janela.adicionar_ecra("Visitas", ecra_visitas)
    janela.adicionar_ecra("Sincronização", ecra_sync)
    janela.navegacao.currentRowChanged.connect(lambda _: (ecra_visitas.atualizar(), ecra_sync.atualizar()))

    if verificar_rede:
        janela._monitor_rede = _MonitorRede(janela, config, estado, armazenamento)
        janela._temporizador = QTimer(janela, interval=INTERVALO_REDE_MS, timeout=janela._monitor_rede.verificar)
        janela._temporizador.start()
        janela._monitor_rede.verificar()
    atualizar_tudo()
    return janela


def main() -> int:
    app = QApplication(sys.argv)
    app.setApplicationName("EucaNutri")
    aplicar_tema(app)
    try:
        config = carregar_config()
    except ConfigEmFalta as erro:
        QMessageBox.critical(None, "EucaNutri", f"Falta o ficheiro de configuração config.json.\nColoque-o num destes sítios:\n{erro}")
        return 1

    armazenamento = Armazenamento(pasta_dados() / "eucanutri.db")
    cliente = ClienteSupabase(config)
    guarda = GuardaSessao()
    sessao = guarda.carregar() or pedir_login(cliente, guarda)
    if sessao is None:
        return 0
    if armazenamento.meta("ultima_atualizacao") is None:
        primeira_descarga(cliente, sessao, armazenamento)

    janela = montar(config, armazenamento, cliente, guarda, pasta_dados() / "fotos", Classificador(caminho_pesos_padrao()))
    janela.show()
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
