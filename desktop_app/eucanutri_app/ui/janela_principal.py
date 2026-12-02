"""Main window: left navigation, stacked screens and a status line."""
from PySide6.QtWidgets import QHBoxLayout, QLabel, QListWidget, QMainWindow, QStackedWidget, QVBoxLayout, QWidget


class JanelaPrincipal(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("EucaNutri")
        self.resize(1280, 800)
        self._indices: dict[str, int] = {}
        self.ecras: dict[str, QWidget] = {}

        self.navegacao = QListWidget(objectName="navegacao")
        self.navegacao.setFixedWidth(210)
        self.pilha = QStackedWidget()
        self.rotulo_estado = QLabel(objectName="estado")
        self.navegacao.currentRowChanged.connect(self.pilha.setCurrentIndex)

        lateral = QVBoxLayout()
        lateral.setContentsMargins(0, 0, 0, 0)
        lateral.setSpacing(0)
        lateral.addWidget(QLabel("🌿 EucaNutri", objectName="marca"))
        lateral.addWidget(self.navegacao)
        lateral.addWidget(self.rotulo_estado)

        corpo = QHBoxLayout()
        corpo.setContentsMargins(0, 0, 0, 0)
        corpo.addLayout(lateral)
        corpo.addWidget(self.pilha, 1)
        centro = QWidget()
        centro.setLayout(corpo)
        self.setCentralWidget(centro)
        self.definir_estado(True, 0)

    def adicionar_ecra(self, nome: str, widget: QWidget) -> None:
        self._indices[nome] = self.pilha.addWidget(widget)
        self.ecras[nome] = widget
        self.navegacao.addItem(nome)
        if self.navegacao.currentRow() < 0:
            self.navegacao.setCurrentRow(0)

    def mostrar_ecra(self, nome: str) -> None:
        self.navegacao.setCurrentRow(self._indices[nome])

    def definir_estado(self, online: bool, pendentes: int) -> None:
        texto = "Online" if online else "Offline"
        if pendentes:
            texto += f" · {pendentes} por enviar"
        self.rotulo_estado.setText(texto)
