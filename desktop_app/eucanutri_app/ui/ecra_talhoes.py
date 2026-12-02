"""All stands: a searchable list; choosing one opens its page. Starred stands show a ★."""
from collections.abc import Callable

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QLabel, QLineEdit, QListWidget, QListWidgetItem, QVBoxLayout, QWidget

from eucanutri_app.dados.armazenamento import Armazenamento
from eucanutri_app.dominio.meus_talhoes import favoritos
from eucanutri_app.dominio.talhao import procurar_talhoes
from eucanutri_app.ui.ecra_talhao import rotulo_talhao


class EcraListaTalhoes(QWidget):
    def __init__(self, armazenamento: Armazenamento, ao_abrir: Callable[[str], None]):
        super().__init__()
        self._arm = armazenamento
        titulo = QLabel("Todos os talhões")
        titulo.setStyleSheet("font-size: 18pt; font-weight: 600;")
        self.procura = QLineEdit(placeholderText="Procurar propriedade, talhão ou região")
        self.procura.textChanged.connect(self._filtrar)
        self.mensagem = QLabel()
        self.mensagem.setProperty("class", "suave")
        self.lista = QListWidget()
        self.lista.itemActivated.connect(lambda item: ao_abrir(item.data(Qt.UserRole)))
        self.lista.itemClicked.connect(lambda item: ao_abrir(item.data(Qt.UserRole)))
        disposicao = QVBoxLayout(self)
        disposicao.setContentsMargins(20, 16, 20, 16)
        for widget in (titulo, self.procura, self.mensagem):
            disposicao.addWidget(widget)
        disposicao.addWidget(self.lista, 1)
        self._filtrar("")

    def atualizar(self) -> None:
        self._filtrar(self.procura.text())

    def _filtrar(self, texto: str) -> None:
        marcados = favoritos(self._arm)
        self.lista.clear()
        for p in sorted(procurar_talhoes(self._arm, texto), key=rotulo_talhao):
            estrela = "★ " if p["id_parcela"] in marcados else ""
            item = QListWidgetItem(estrela + (rotulo_talhao(p) or p["id_parcela"]))
            item.setData(Qt.UserRole, p["id_parcela"])
            self.lista.addItem(item)
        if self.lista.count():
            self.mensagem.setText(f"{self.lista.count()} talhão(ões)")
        elif texto:
            self.mensagem.setText("Nenhum talhão encontrado.")
        else:
            self.mensagem.setText("Sem dados: sincronize para descarregar os talhões.")
