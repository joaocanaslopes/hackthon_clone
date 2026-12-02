"""Card widget used on the stand screen."""
from html import escape

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QFrame, QLabel, QVBoxLayout

from eucanutri_app.ui.tema import CORES_CLASSE


def chip_classe(classe: str | None) -> str:
    if not classe:
        return '<span style="color:#6B7770">sem dados</span>'
    cor = CORES_CLASSE.get(classe, "#6B7770")
    return f'<span style="color:{cor}; font-weight:600">{escape(classe)}</span>'


class Cartao(QFrame):
    def __init__(self, titulo: str, parent=None):
        super().__init__(parent, objectName="cartao")
        self._titulo = QLabel(titulo)
        self._titulo.setProperty("class", "tituloCartao")
        self._corpo = QLabel()
        self._corpo.setTextFormat(Qt.RichText)
        self._corpo.setWordWrap(True)
        self._corpo.setAlignment(Qt.AlignTop | Qt.AlignLeft)
        self._corpo.setStyleSheet("background: transparent;")
        disposicao = QVBoxLayout(self)
        disposicao.setContentsMargins(14, 12, 14, 12)
        disposicao.addWidget(self._titulo)
        disposicao.addWidget(self._corpo, 1)

    def definir_html(self, html: str) -> None:
        self._corpo.setText(html)

    def texto(self) -> str:
        from PySide6.QtGui import QTextDocument

        documento = QTextDocument()
        documento.setHtml(self._corpo.text())
        return documento.toPlainText()
