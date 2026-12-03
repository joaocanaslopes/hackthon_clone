"""Main window: left navigation, stacked screens and a status line."""
from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtGui import QPixmap
from PySide6.QtWidgets import QHBoxLayout, QLabel, QListWidget, QMainWindow, QStackedWidget, QVBoxLayout, QWidget


def _marca() -> QWidget:
    """App icon + name (the real icon, not an emoji that renders differently per Windows version)."""
    marca = QWidget(objectName="marcaCaixa")
    icone = QLabel()
    icone.setPixmap(QPixmap(str(Path(__file__).with_name("icone.png"))).scaled(
        26, 26, Qt.KeepAspectRatio, Qt.SmoothTransformation))
    icone.setStyleSheet("background: transparent;")
    disposicao = QHBoxLayout(marca)
    disposicao.setContentsMargins(16, 14, 16, 6)
    disposicao.setSpacing(8)
    disposicao.addWidget(icone)
    disposicao.addWidget(QLabel("EucaNutri", objectName="marca"), 1)
    return marca


class JanelaPrincipal(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("EucaNutri")
        self.resize(1280, 800)
        self._indices: dict[str, int] = {}
        self.ecras: dict[str, QWidget] = {}
        self._linhas: list[str] = []  # sidebar row -> screen name

        self.navegacao = QListWidget(objectName="navegacao")
        self.navegacao.setFixedWidth(210)
        self.pilha = QStackedWidget()
        self.rotulo_estado = QLabel(objectName="estado")
        self.rotulo_dados = QLabel("Dados ainda não descarregados", objectName="estadoDados")
        self.navegacao.currentRowChanged.connect(self._linha_escolhida)
        # Clicking the item that is already selected (e.g. back to the home page from a stand) must also switch.
        self.navegacao.itemClicked.connect(lambda item: self._linha_escolhida(self.navegacao.row(item)))

        lateral = QVBoxLayout()
        lateral.setContentsMargins(0, 0, 0, 0)
        lateral.setSpacing(0)
        lateral.addWidget(_marca())
        lateral.addWidget(self.navegacao)
        lateral.addWidget(self.rotulo_estado)
        lateral.addWidget(self.rotulo_dados)

        corpo = QHBoxLayout()
        corpo.setContentsMargins(0, 0, 0, 0)
        corpo.addLayout(lateral)
        corpo.addWidget(self.pilha, 1)
        centro = QWidget()
        centro.setLayout(corpo)
        self.setCentralWidget(centro)
        self.definir_estado(True, 0)

    def adicionar_ecra(self, nome: str, widget: QWidget, na_navegacao: bool = True) -> None:
        """Screens outside the sidebar (a stand's page, the visit wizard) are opened from other screens."""
        self._indices[nome] = self.pilha.addWidget(widget)
        self.ecras[nome] = widget
        if na_navegacao:
            self._linhas.append(nome)
            self.navegacao.addItem(nome)
            if self.navegacao.currentRow() < 0:
                self.navegacao.setCurrentRow(0)

    def _linha_escolhida(self, linha: int) -> None:
        if 0 <= linha < len(self._linhas):
            self.pilha.setCurrentIndex(self._indices[self._linhas[linha]])

    def mostrar_ecra(self, nome: str) -> None:
        if nome in self._linhas:
            self.navegacao.setCurrentRow(self._linhas.index(nome))
            self._linha_escolhida(self._linhas.index(nome))
        else:
            self.pilha.setCurrentIndex(self._indices[nome])

    def mostrar_na_navegacao(self, nome: str, visivel: bool) -> None:
        """Hide a sidebar entry that would only repeat another screen (the screen itself stays reachable)."""
        if nome in self._linhas:
            self.navegacao.item(self._linhas.index(nome)).setHidden(not visivel)

    def definir_ultima_atualizacao(self, quando_iso: str | None) -> None:
        """Show how old the local data is, so classes seen offline are not mistaken for today's."""
        if not quando_iso:
            self.rotulo_dados.setText("Dados ainda não descarregados")
            return
        from datetime import datetime

        try:
            quando = datetime.fromisoformat(quando_iso).astimezone()
        except ValueError:
            self.rotulo_dados.setText("")
            return
        self.rotulo_dados.setText(f"Dados de {quando:%d/%m}, {quando:%H:%M}")
        self.rotulo_dados.setToolTip(f"Última atualização dos dados: {quando:%d/%m/%Y %H:%M}")

    def ecra_atual(self) -> str:
        return next(n for n, w in self.ecras.items() if w is self.pilha.currentWidget())

    def definir_estado(self, online: bool, pendentes: int) -> None:
        texto = "● Online" if online else "● Offline"
        if pendentes:
            texto += f" · {pendentes} por enviar"
        self.rotulo_estado.setText(texto)
        self.rotulo_estado.setToolTip("Sem internet: as visitas ficam guardadas e são enviadas na próxima sincronização."
                                      if not online else "")
        self.rotulo_estado.setProperty("offline", not online)
        self.rotulo_estado.style().unpolish(self.rotulo_estado)
        self.rotulo_estado.style().polish(self.rotulo_estado)
