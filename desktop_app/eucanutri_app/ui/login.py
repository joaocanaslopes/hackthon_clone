"""Login dialog: email + password against Supabase Auth."""
import httpx
from PySide6.QtCore import Signal
from PySide6.QtWidgets import QDialog, QFormLayout, QLabel, QLineEdit, QPushButton, QVBoxLayout

from eucanutri_app.sync.cliente import ClienteSupabase, Sessao, SemRede


class DialogoLogin(QDialog):
    sessao_obtida = Signal(Sessao)

    def __init__(self, cliente: ClienteSupabase, parent=None):
        super().__init__(parent)
        self._cliente = cliente
        self.setWindowTitle("EucaNutri · Entrar")
        self.setMinimumWidth(380)
        titulo = QLabel("🌿 EucaNutri")
        titulo.setStyleSheet("font-size: 18pt; font-weight: 600; color: #2E6B3F;")
        self.email = QLineEdit(placeholderText="email@raiz.pt")
        self.senha = QLineEdit(echoMode=QLineEdit.Password)
        self.erro = QLabel(styleSheet="color: #C0392B;")
        self.erro.setWordWrap(True)
        self.botao = QPushButton("Entrar")
        self.botao.setProperty("class", "primario")
        self.botao.clicked.connect(self._entrar)
        self.senha.returnPressed.connect(self._entrar)
        formulario = QFormLayout()
        formulario.addRow("Email", self.email)
        formulario.addRow("Palavra-passe", self.senha)
        disposicao = QVBoxLayout(self)
        disposicao.setContentsMargins(24, 24, 24, 24)
        disposicao.addWidget(titulo)
        disposicao.addWidget(QLabel("Entre com a sua conta de técnico."))
        disposicao.addLayout(formulario)
        disposicao.addWidget(self.erro)
        disposicao.addWidget(self.botao)

    def _entrar(self) -> None:
        self.erro.clear()
        try:
            sessao = self._cliente.entrar(self.email.text().strip(), self.senha.text())
        except SemRede:
            self.erro.setText("Sem ligação à internet. O primeiro acesso precisa de rede.")
            return
        except httpx.HTTPStatusError:
            self.erro.setText("Email ou palavra-passe incorretos.")
            return
        self.senha.clear()
        self.sessao_obtida.emit(sessao)
        self.accept()
