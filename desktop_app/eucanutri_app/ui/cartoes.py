"""Card used on the stand screen: a green title over its content, in a white bordered card."""
from html import escape

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QFrame, QHBoxLayout, QLabel, QVBoxLayout, QWidget

from eucanutri_app.ui.tema import COR_SUAVE, CORES_CLASSE


def chip_classe(classe: str | None, inquebravel: bool = False) -> str:
    """A class as coloured rich text; inquebravel keeps "Muito baixa" on one line."""
    if not classe:
        return f'<span style="color:{COR_SUAVE}">sem dados</span>'
    cor = CORES_CLASSE.get(classe, COR_SUAVE)
    texto = escape(classe).replace(" ", "&nbsp;") if inquebravel else escape(classe)
    return f'<span style="color:{cor}; font-weight:600">{texto}</span>'


def cartao_kpi(nome: str, forma: str, cor: str):
    """A KPI card: an outlined round icon, the label, a big number and a small note."""
    from eucanutri_app.ui.icones import pixmap

    caixa = QFrame(objectName="kpi")
    circulo = QLabel()
    circulo.setFixedSize(42, 42)
    circulo.setAlignment(Qt.AlignCenter)
    circulo.setPixmap(pixmap(forma, cor, 20))
    circulo.setStyleSheet(f"background: white; border: 1px solid {cor}; border-radius: 21px;")
    rotulo = QLabel(nome)
    rotulo.setProperty("class", "suave")
    valor = QLabel("—")
    valor.setProperty("class", "kpiValor")
    nota = QLabel("")
    nota.setProperty("class", "kpiNota")
    linha = QHBoxLayout()
    linha.setSpacing(8)
    linha.addWidget(valor)
    linha.addWidget(nota, 0, Qt.AlignBottom)
    linha.addStretch(1)
    textos = QVBoxLayout()
    textos.setSpacing(0)
    textos.addWidget(rotulo)
    textos.addLayout(linha)
    disposicao = QHBoxLayout(caixa)
    disposicao.setContentsMargins(16, 12, 16, 12)
    disposicao.setSpacing(13)
    disposicao.addWidget(circulo)
    disposicao.addLayout(textos, 1)
    return caixa, valor, nota


class Cartao(QFrame):
    def __init__(self, titulo: str, parent=None):
        super().__init__(parent, objectName="secao")
        self._titulo = QLabel(titulo)
        self._titulo.setProperty("class", "tituloCartao")
        self._corpo = QLabel()
        self._corpo.setTextFormat(Qt.RichText)
        self._corpo.setWordWrap(True)
        self._corpo.setAlignment(Qt.AlignTop | Qt.AlignLeft)
        self._corpo.setStyleSheet("background: transparent;")
        disposicao = QVBoxLayout(self)
        disposicao.setContentsMargins(16, 14, 16, 14)
        disposicao.setSpacing(6)
        disposicao.addWidget(self._titulo)
        disposicao.addWidget(self._corpo, 1)

    def definir_html(self, html: str) -> None:
        self._corpo.setText(html)
        self._ajustar_altura()

    def _ajustar_altura(self) -> None:
        """QLabel underestimates the height of rich-text tables; measure the laid-out document instead."""
        from PySide6.QtGui import QTextDocument

        documento = QTextDocument()
        documento.setDefaultFont(self._corpo.font())
        documento.setHtml(self._corpo.text())
        documento.setTextWidth(max(self._corpo.width(), 440))
        self._corpo.setMinimumHeight(int(documento.size().height()) + 4)

    def resizeEvent(self, evento):
        super().resizeEvent(evento)
        self._ajustar_altura()

    def texto(self) -> str:
        from PySide6.QtGui import QTextDocument

        documento = QTextDocument()
        documento.setHtml(self._corpo.text())
        return documento.toPlainText()


# --- Figma Make design pieces -------------------------------------------------------------------------------------

NIVEIS = ("Muito baixa", "Baixa", "Média", "Alta", "Muito alta")
CORES_NIVEL = {1: "#A93535", 2: "#DC8B2F", 3: "#78909C", 4: "#8FC96B", 5: "#27794D"}


def nivel(classe: str | None) -> int | None:
    return NIVEIS.index(classe) + 1 if classe in NIVEIS else None


def etiqueta(texto: str, tom: str = "neutro") -> QLabel:
    """An outlined badge: tom = aviso (amber), bem (green), azul, rascunho, pendente or neutro."""
    classe = {"aviso": "badgeAviso", "bem": "badgeBem", "azul": "badgeAzul", "rascunho": "badgeRascunho",
              "pendente": "badgePendente"}.get(tom, "badge")
    rotulo = QLabel(texto)
    rotulo.setProperty("class", classe)
    return rotulo


def cabeca_cartao(eyebrow: str, titulo: str, direita=None) -> QHBoxLayout:
    """Card head: small uppercase line over a green title, an optional widget on the right."""
    pequeno = QLabel(eyebrow.upper())
    pequeno.setProperty("class", "eyebrow")
    grande = QLabel(titulo)
    grande.setProperty("class", "tituloCartao")
    textos = QVBoxLayout()
    textos.setSpacing(2)
    textos.addWidget(pequeno)
    textos.addWidget(grande)
    linha = QHBoxLayout()
    linha.setContentsMargins(0, 0, 0, 0)
    linha.addLayout(textos, 1)
    if direita is not None:
        linha.addWidget(direita, 0, Qt.AlignVCenter)
    return linha


class LinhaEscala(QFrame):
    """One measurement as in the design: nutrient and value, a five-step track (the measured class solid and ringed,
    the others faint), and the class name in its colour."""

    def __init__(self, nutriente: str, valor: str, classe: str | None, parent=None):
        super().__init__(parent, objectName="linhaEscala")
        self.nutriente, self.valor, self.classe = nutriente, valor, classe
        self.setMinimumHeight(38)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setToolTip(f"{nutriente}: {valor} · {classe or 'sem classe'}")

    def texto(self) -> str:
        return f"{self.nutriente} {self.valor} {self.classe or 'sem classe'}"

    def paintEvent(self, _evento):
        from PySide6.QtCore import QRectF
        from PySide6.QtGui import QColor, QFont, QPainter, QPen

        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        largura, altura = self.width(), self.height()
        p.setPen(QPen(QColor("#EEF1EF"), 1))
        p.drawLine(0, 0, largura, 0)
        meio = altura / 2
        letra = QFont(self.font())
        letra.setPointSizeF(10)
        letra.setBold(True)
        p.setFont(letra)
        p.setPen(QColor("#17231D"))
        p.drawText(QRectF(0, 0, 34, altura), Qt.AlignLeft | Qt.AlignVCenter, self.nutriente)
        pequena = QFont(self.font())
        pequena.setPointSizeF(8)
        p.setFont(pequena)
        p.setPen(QColor(COR_SUAVE))
        p.drawText(QRectF(34, 0, 76, altura), Qt.AlignLeft | Qt.AlignVCenter, self.valor)
        n = nivel(self.classe)
        x0, x1 = 118, largura - 84
        if n is None:
            p.drawText(QRectF(x0, 0, x1 - x0, altura), Qt.AlignLeft | Qt.AlignVCenter, "sem classe")
            return
        passo = (x1 - x0 - 4 * 4) / 5
        for i in range(1, 6):
            cor = QColor(CORES_NIVEL[i])
            caixa = QRectF(x0 + (i - 1) * (passo + 4), meio - 4, passo, 8)
            if i == n:
                p.setPen(QPen(cor, 1.2))
                p.setBrush(Qt.NoBrush)
                p.drawRoundedRect(caixa.adjusted(-3, -3, 3, 3), 4, 4)
                p.setPen(Qt.NoPen)
                p.setBrush(cor)
            else:
                cor.setAlphaF(0.23)
                p.setPen(Qt.NoPen)
                p.setBrush(cor)
            p.drawRoundedRect(caixa, 2, 2)
        negrito = QFont(self.font())
        negrito.setPointSizeF(8)
        negrito.setBold(True)
        p.setFont(negrito)
        p.setPen(QColor(CORES_NIVEL[n]))
        p.drawText(QRectF(x1, 0, 84, altura), Qt.AlignRight | Qt.AlignVCenter, self.classe)


def valor_medicao(m) -> str:
    if m.valor is None:
        return "—"
    return f"{m.valor:g} {m.unidade}".replace(".", ",").strip()


class CartaoResultados(QFrame):
    """Lab results card: sample date, title, "Mais recente" badge, the colour key, then one scale row per nutrient."""

    MESES = ("jan.", "fev.", "mar.", "abr.", "mai.", "jun.", "jul.", "ago.", "set.", "out.", "nov.", "dez.")

    def __init__(self, titulo: str, rotulo_data: str, parent=None):
        super().__init__(parent, objectName="secao")
        self._rotulo_data = rotulo_data
        self._eyebrow = QLabel()
        self._eyebrow.setProperty("class", "eyebrow")
        grande = QLabel(titulo)
        grande.setProperty("class", "tituloCartao")
        self._recente = etiqueta("Mais recente", "bem")
        textos = QVBoxLayout()
        textos.setSpacing(2)
        textos.addWidget(self._eyebrow)
        textos.addWidget(grande)
        cabeca = QHBoxLayout()
        cabeca.addLayout(textos, 1)
        cabeca.addWidget(self._recente, 0, Qt.AlignTop)
        chave = QLabel(f"<span style='color:#D7884D'>■</span> Em carência &nbsp;&nbsp; "
                       f"<span style='color:#74A77F'>■</span> Dentro do intervalo")
        chave.setProperty("class", "pequeno")
        chave.setAlignment(Qt.AlignRight)
        self._linhas = QVBoxLayout()
        self._linhas.setSpacing(0)
        self._vazio = QLabel("sem dados")
        self._vazio.setProperty("class", "suave")
        disposicao = QVBoxLayout(self)
        disposicao.setContentsMargins(18, 16, 18, 16)
        disposicao.setSpacing(6)
        disposicao.addLayout(cabeca)
        disposicao.addWidget(chave)
        disposicao.addLayout(self._linhas)
        disposicao.addWidget(self._vazio)
        disposicao.addStretch(1)

    def definir(self, medicoes) -> None:
        while self._linhas.count():
            item = self._linhas.takeAt(0)
            widget = item.widget()
            if widget is not None:
                widget.hide()
                widget.deleteLater()
        tem = bool(medicoes) and any(m.valor is not None for m in medicoes)
        self._vazio.setVisible(not tem)
        self._recente.setVisible(tem)
        data = next((m.data for m in medicoes or [] if m.data), None)
        if data is not None and hasattr(data, "month"):
            quando = f"{data.day} {self.MESES[data.month - 1]} {data.year}"
        else:
            quando = "sem data"
        self._eyebrow.setText(f"{self._rotulo_data}: {quando}".upper())
        if tem:
            for m in medicoes:
                self._linhas.addWidget(LinhaEscala(m.nutriente, valor_medicao(m), m.classe if m.valor is not None else None))

    def texto(self) -> str:
        if self._vazio.isVisible() or not self._linhas.count():
            return "sem dados"
        return "\n".join(self._linhas.itemAt(i).widget().texto() for i in range(self._linhas.count())
                         if self._linhas.itemAt(i).widget())


def linha_contexto(icone_nome: str, fundo: str, cor: str, titulo: str, detalhe: str, badge: QLabel,
                   texto_icone: str = "") -> QWidget:
    """A context row: a tinted square icon, the factor and its detail, a badge on the right."""
    from eucanutri_app.ui.icones import pixmap

    caixa = QFrame(objectName="linhaContexto")
    caixa.setStyleSheet("QFrame#linhaContexto { border: none; border-top: 1px solid #EDF0EE; background: transparent; }")
    quadrado = QLabel(texto_icone)
    quadrado.setFixedSize(30, 30)
    quadrado.setAlignment(Qt.AlignCenter)
    if not texto_icone:
        quadrado.setPixmap(pixmap(icone_nome, cor, 16))
    quadrado.setStyleSheet(f"background: {fundo}; color: {cor}; border-radius: 7px; font-weight: 700; font-size: 8.5pt;")
    nome = QLabel(titulo)
    nome.setStyleSheet("font-weight: 700; font-size: 9pt;")
    pequeno = QLabel(detalhe)
    pequeno.setProperty("class", "pequeno")
    textos = QVBoxLayout()
    textos.setSpacing(1)
    textos.addWidget(nome)
    textos.addWidget(pequeno)
    linha = QHBoxLayout(caixa)
    linha.setContentsMargins(0, 9, 0, 9)
    linha.setSpacing(9)
    linha.addWidget(quadrado)
    linha.addLayout(textos, 1)
    linha.addWidget(badge, 0, Qt.AlignVCenter)
    return caixa


def item_cronologia(data: str, texto: str, ultimo: bool = False) -> QWidget:
    """One timeline entry: a ring on a thin vertical line, the date in bold and a short line of text."""
    caixa = QWidget(objectName="transparente")
    anel = QLabel()
    anel.setFixedSize(10, 10)
    anel.setStyleSheet("border: 2px solid #2E9E57; border-radius: 5px;")
    linha_vertical = QFrame()
    linha_vertical.setFixedWidth(1)
    linha_vertical.setStyleSheet("background: #B8C4BF;" if not ultimo else "background: transparent;")
    marca = QVBoxLayout()
    marca.setContentsMargins(0, 3, 0, 0)
    marca.setSpacing(2)
    marca.addWidget(anel, 0, Qt.AlignHCenter)
    marca.addWidget(linha_vertical, 1, Qt.AlignHCenter)
    quando = QLabel(data)
    quando.setStyleSheet("font-weight: 700; font-size: 9pt;")
    descricao = QLabel(texto)
    descricao.setProperty("class", "pequeno")
    descricao.setWordWrap(True)
    textos = QVBoxLayout()
    textos.setSpacing(1)
    textos.setContentsMargins(0, 0, 0, 8)
    textos.addWidget(quando)
    textos.addWidget(descricao)
    linha = QHBoxLayout(caixa)
    linha.setContentsMargins(0, 0, 0, 0)
    linha.setSpacing(9)
    linha.addLayout(marca)
    linha.addLayout(textos, 1)
    return caixa
