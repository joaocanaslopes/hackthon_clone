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
from eucanutri_app.ui.ecra_foto import EcraAnalisarFoto
from eucanutri_app.ui.ecra_sincronizacao import EcraSincronizacao
from eucanutri_app.ui.ecra_relatorios import EcraRelatorios
from eucanutri_app.ui.ecra_talhao import EcraTalhao
from eucanutri_app.ui.ecra_talhoes import EcraListaTalhoes
from eucanutri_app.ui.ecra_visita import EcraVisita
from eucanutri_app.ui.ecra_visitas import EcraVisitas
from eucanutri_app.ui.inicio import EcraInicio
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


class _PosicaoInicial(QObject):
    """Asks Windows for the laptop's location once; when it is inside a stand, the home page shows it first."""

    def __init__(self, janela, ecra_inicio):
        super().__init__(janela)
        self._inicio = ecra_inicio
        try:
            from PySide6.QtPositioning import QGeoPositionInfoSource

            self._fonte = QGeoPositionInfoSource.createDefaultSource(self)
        except ImportError:
            self._fonte = None
        # Slots on this QObject (not lambdas): Qt drops the connections when the window is destroyed, so a late
        # location error can never reach a deleted home page.
        if self._fonte is None:
            QTimer.singleShot(0, self, self.indisponivel)
        else:
            self._fonte.positionUpdated.connect(self.recebida)
            self._fonte.errorOccurred.connect(self.indisponivel)
            self._fonte.requestUpdate(20_000)

    @Slot()
    def indisponivel(self, *_erro) -> None:
        self._inicio.localizacao_indisponivel()

    @Slot(object)
    def recebida(self, posicao) -> None:
        coordenada = posicao.coordinate()
        self._inicio.definir_posicao(coordenada.latitude(), coordenada.longitude())


def montar(config, armazenamento, cliente, guarda, pasta_fotos, classificador,
           com_mapa: bool = True, verificar_rede: bool = True,
           com_localizacao: bool = True) -> JanelaPrincipal:
    estado = {"online": True}
    janela = JanelaPrincipal()
    motor = motor_atual()
    ecra_visita = EcraVisita(armazenamento, classificador, motor, pasta_fotos=pasta_fotos)

    origem = {"ecra": "Início"}  # where "Voltar" on a stand's page goes back to

    def editar(id_visita: str) -> None:
        ecra_visita.abrir(id_visita)
        janela.mostrar_ecra("Nova visita")

    def criar_visita(id_parcela: str) -> str:
        parcela = next(iter(armazenamento.linhas("parcelas_talhoes", id_parcela=id_parcela)), {})
        atual = guarda.carregar()
        visita = nova_visita(id_parcela, parcela, atual.nome if atual else "")
        armazenamento.guardar_visita(visita, "rascunho")
        return visita["id_visita_verif_carencia"]

    def comecar_visita(id_parcela: str) -> None:
        editar(criar_visita(id_parcela))

    def abrir_talhao(id_parcela: str) -> None:
        origem["ecra"] = janela.ecra_atual() if janela.ecra_atual() != "Talhão" else origem["ecra"]
        ecra_talhao.abrir(id_parcela)
        janela.mostrar_ecra("Talhão")

    def analisar_foto_do_talhao(id_parcela: str) -> None:
        ecra_foto.escolher_talhao(id_parcela)
        janela.mostrar_ecra("Analisar foto")

    def guardar_foto_em_visita(caminho, probabilidades: dict, id_parcela: str) -> None:
        id_visita = criar_visita(id_parcela)
        visita = armazenamento.visita(id_visita)
        visita["_imagem"] = probabilidades
        armazenamento.guardar_visita(visita, "rascunho")
        ecra_visita.abrir(id_visita)
        ecra_visita.adicionar_foto(caminho)
        ecra_visita.mostrar_passo(3)  # "Fotos e classificação"
        janela.mostrar_ecra("Nova visita")

    ecra_inicio = EcraInicio(armazenamento, ao_abrir=abrir_talhao, com_satelite=com_mapa,
                             online=lambda: estado["online"])
    ecra_foto = EcraAnalisarFoto(armazenamento, classificador, ao_guardar_em_visita=guardar_foto_em_visita)
    ecra_lista = EcraListaTalhoes(armazenamento, ao_abrir=abrir_talhao)
    ecra_talhao = EcraTalhao(armazenamento, ao_nova_visita=comecar_visita, ao_analisar_foto=analisar_foto_do_talhao,
                             ao_voltar=lambda: janela.mostrar_ecra(origem["ecra"]), com_mapa=com_mapa,
                             online=lambda: estado["online"])
    ecra_relatorios = EcraRelatorios(armazenamento, motor)

    def abrir_relatorio(id_visita: str) -> None:
        ecra_relatorios.abrir(id_visita)
        janela.mostrar_ecra("Relatórios")

    ecra_visitas = EcraVisitas(armazenamento, motor, ao_editar=editar,
                               ao_nova_visita=lambda: janela.mostrar_ecra("Início"),
                               ao_abrir_relatorio=abrir_relatorio)
    ecra_sync = EcraSincronizacao(armazenamento, sincronizar=lambda: sincronizar(cliente, guarda, armazenamento),
                                  ao_sessao_expirada=lambda: pedir_login(cliente, guarda, janela))

    def atualizar_tudo() -> None:
        ecra_inicio.atualizar()
        ecra_lista.atualizar()
        ecra_visitas.atualizar()
        ecra_relatorios.atualizar()
        ecra_sync.atualizar()
        janela.definir_estado(estado["online"], len(armazenamento.visitas("pendente")))
        janela.definir_ultima_atualizacao(armazenamento.meta("ultima_atualizacao"))
        # With nothing assigned, the home page already lists every stand: don't offer the same list twice.

    def visita_concluida(_id: str) -> None:
        atualizar_tudo()
        janela.mostrar_ecra("Visitas")

    def ao_mudar_de_ecra(_linha: int) -> None:
        ecra_visitas.atualizar()
        ecra_sync.atualizar()
        ecra_lista.atualizar()  # stars may have changed on a stand's page
        ecra_relatorios.atualizar()

    ecra_visita.concluida.connect(visita_concluida)
    ecra_sync.sincronizado.connect(atualizar_tudo)
    janela.adicionar_ecra("Início", ecra_inicio)
    janela.adicionar_ecra("Talhões", ecra_lista)
    janela.adicionar_ecra("Analisar foto", ecra_foto)
    janela.adicionar_ecra("Visitas", ecra_visitas)
    janela.adicionar_ecra("Relatórios", ecra_relatorios)
    janela.adicionar_ecra("Sincronização", ecra_sync)
    janela.adicionar_ecra("Talhão", ecra_talhao, na_navegacao=False)
    janela.adicionar_ecra("Nova visita", ecra_visita, na_navegacao=False)
    janela.navegacao.currentRowChanged.connect(ao_mudar_de_ecra)
    janela.navegacao.itemClicked.connect(lambda item: item.text() == "Início" and ecra_inicio.atualizar())
    if com_localizacao:
        janela._posicao = _PosicaoInicial(janela, ecra_inicio)

    if verificar_rede:
        janela._monitor_rede = _MonitorRede(janela, config, estado, armazenamento)
        janela._temporizador = QTimer(janela, interval=INTERVALO_REDE_MS, timeout=janela._monitor_rede.verificar)
        janela._temporizador.start()
        janela._monitor_rede.verificar()
    def mostrar_utilizador() -> None:
        atual = guarda.carregar()
        janela.definir_utilizador(atual.nome if atual else "")

    def terminar_sessao() -> None:
        resposta = QMessageBox.question(janela, "Terminar sessão",
                                        "Terminar a sessão neste computador? As visitas por enviar ficam guardadas "
                                        "e são enviadas quando voltar a entrar.")
        if resposta != QMessageBox.Yes:
            return
        guarda.apagar()
        if pedir_login(cliente, guarda, janela) is None:
            janela.close()
            return
        mostrar_utilizador()

    def sincronizar_agora() -> None:
        janela.mostrar_ecra("Sincronização")
        ecra_sync.iniciar()

    janela.terminar_sessao.connect(terminar_sessao)
    janela.pedido_sincronizar.connect(sincronizar_agora)
    mostrar_utilizador()
    atualizar_tudo()
    return janela


def main() -> int:
    if sys.platform == "win32":
        # Own taskbar identity, so Windows groups and pins EucaNutri with its icon (not as "python").
        import ctypes

        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("RAIZ.EucaNutri")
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
    janela.showMaximized()
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
