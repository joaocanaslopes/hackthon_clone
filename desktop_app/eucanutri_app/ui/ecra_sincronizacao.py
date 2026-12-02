"""Sync screen: last refresh, pending visits, errors, and a "sync now" button (runs in a worker thread)."""
from collections.abc import Callable
from html import escape

from PySide6.QtCore import QObject, QRunnable, QThreadPool, Signal
from PySide6.QtWidgets import QLabel, QPushButton, QVBoxLayout, QWidget

from eucanutri_app.dados.armazenamento import Armazenamento
from eucanutri_app.sync.enviar import ResultadoEnvio


class _Sinais(QObject):
    terminou = Signal(object)
    falhou = Signal(str)


class _Tarefa(QRunnable):
    def __init__(self, funcao):
        super().__init__()
        self.sinais = _Sinais()
        self._funcao = funcao

    def run(self):
        try:
            self.sinais.terminou.emit(self._funcao())
        except Exception as erro:
            self.sinais.falhou.emit(str(erro) or type(erro).__name__)


class EcraSincronizacao(QWidget):
    sincronizado = Signal()

    def __init__(self, armazenamento: Armazenamento, sincronizar: Callable[[], ResultadoEnvio],
                 ao_sessao_expirada: Callable[[], None]):
        super().__init__()
        self._arm, self._sincronizar, self._ao_sessao_expirada = armazenamento, sincronizar, ao_sessao_expirada
        self._tarefa = None
        titulo = QLabel("Sincronização")
        titulo.setStyleSheet("font-size: 16pt; font-weight: 600;")
        self.rotulo_atualizacao = QLabel()
        self.rotulo_pendentes = QLabel()
        self.rotulo_resultado = QLabel()
        self.rotulo_resultado.setWordWrap(True)
        self.botao = QPushButton("Sincronizar agora")
        self.botao.setProperty("class", "primario")
        self.botao.clicked.connect(self.iniciar)
        disposicao = QVBoxLayout(self)
        disposicao.setContentsMargins(20, 16, 20, 16)
        for widget in (titulo, self.rotulo_atualizacao, self.rotulo_pendentes, self.botao, self.rotulo_resultado):
            disposicao.addWidget(widget)
        disposicao.addStretch(1)
        self.atualizar()

    def atualizar(self) -> None:
        ultima = self._arm.meta("ultima_atualizacao")
        self.rotulo_atualizacao.setText(f"Última atualização dos dados: {ultima[:16].replace('T', ' ') if ultima else 'nunca'}")
        n = len(self._arm.visitas("pendente"))
        self.rotulo_pendentes.setText(f"{n} visita(s) por enviar")

    def iniciar(self) -> None:
        self.botao.setEnabled(False)
        self.rotulo_resultado.setText("A sincronizar…")
        self._tarefa = _Tarefa(self._sincronizar)
        self._tarefa.sinais.terminou.connect(self._terminou)
        self._tarefa.sinais.falhou.connect(self._falhou)
        QThreadPool.globalInstance().start(self._tarefa)

    def _terminou(self, resultado: ResultadoEnvio) -> None:
        self.botao.setEnabled(True)
        self.atualizar()
        if resultado.sessao_expirada:
            self.rotulo_resultado.setText("A sessão expirou: entre de novo. As visitas continuam guardadas.")
            self._ao_sessao_expirada()
            return
        texto = f"{resultado.enviadas} visita(s) enviada(s)."
        if resultado.falhadas:
            texto += "<br><b>Não enviadas:</b><br>" + "<br>".join(f"{escape(i)}: {escape(m)}" for i, m in resultado.falhadas)
        self.rotulo_resultado.setText(texto)
        self.sincronizado.emit()

    def _falhou(self, mensagem: str) -> None:
        self.botao.setEnabled(True)
        self.rotulo_resultado.setText(f"Não foi possível sincronizar: {escape(mensagem)}")
