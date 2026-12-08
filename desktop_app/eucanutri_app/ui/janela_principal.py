"""Main window, laid out as the team's Figma Make design: a green top bar with the brand and data status, a white
sidebar with the navigation, and for each screen a white page bar (small context line over the page title) above it."""
from PySide6.QtCore import QRectF, QSize, Qt, Signal
from PySide6.QtGui import QColor, QFont, QPainter
from PySide6.QtWidgets import (QFrame, QHBoxLayout, QLabel, QListWidget, QMainWindow, QMenu, QPushButton, QSizeGrip,
                               QStackedWidget, QStyledItemDelegate, QToolButton, QVBoxLayout, QWidget)

from eucanutri_app.ui.icones import icone, pixmap
from eucanutri_app.ui.tema import VERDE

ICONES = {"Início": "casa", "Página inicial": "casa", "Todos os talhões": "mapa", "Talhões": "mapa", "Analisar foto": "camara",
          "Nova visita": "documento", "Visitas": "documento", "Relatórios": "grafico", "Sincronização": "sincronizar"}
CINZA_NAVEGACAO = "#596A62"
CONTADOR = Qt.UserRole + 1


class DelegadoNavegacao(QStyledItemDelegate):
    """Sidebar rows as styled by the theme, plus the design's round green counter (pending visits on Sincronização)."""

    def paint(self, p: QPainter, opcao, indice):
        super().paint(p, opcao, indice)
        n = indice.data(CONTADOR)
        if not n:
            return
        p.save()
        p.setRenderHint(QPainter.Antialiasing)
        caixa = QRectF(opcao.rect)
        circulo = QRectF(caixa.right() - 34, caixa.center().y() - 11, 22, 22)
        p.setPen(Qt.NoPen)
        p.setBrush(QColor(VERDE))
        p.drawEllipse(circulo)
        letra = QFont(opcao.font)
        letra.setPointSizeF(8)
        letra.setBold(True)
        p.setFont(letra)
        p.setPen(QColor("#FFFFFF"))
        p.drawText(circulo, Qt.AlignCenter, str(n) if n < 100 else "99+")
        p.restore()


class BarraTopo(QWidget):
    """The green bar doubles as the window's title bar (the window has no Windows frame): drag it to move the window,
    double-click it to maximise or restore."""

    def mousePressEvent(self, evento):
        if evento.button() == Qt.LeftButton and self.window().windowHandle() is not None:
            self.window().windowHandle().startSystemMove()
        super().mousePressEvent(evento)

    def mouseDoubleClickEvent(self, evento):
        janela = self.window()
        janela.showNormal() if janela.isMaximized() else janela.showMaximized()
        super().mouseDoubleClickEvent(evento)


def _botao_janela(texto: str, nome: str, dica: str) -> QPushButton:
    botao = QPushButton(texto, objectName=nome)
    botao.setFixedSize(46, 34)
    botao.setToolTip(dica)
    botao.setFocusPolicy(Qt.NoFocus)
    return botao


def _barra_topo(rotulo_dados: QLabel) -> QWidget:
    """Brand on the left (leaf in a white circle), data status on the right, then the window buttons."""
    barra = BarraTopo(objectName="barraTopo")
    barra.setFixedHeight(60)
    barra.setAttribute(Qt.WA_StyledBackground, True)
    circulo = QLabel()
    circulo.setFixedSize(34, 34)
    circulo.setAlignment(Qt.AlignCenter)
    circulo.setPixmap(pixmap("folha", VERDE, 20))
    circulo.setStyleSheet("background: white; border-radius: 17px;")
    nome = QLabel("EucaNutri", objectName="marca")
    wifi = QLabel()
    wifi.setPixmap(pixmap("wifi", "#FFFFFF", 15))
    ajuda = QLabel()
    ajuda.setFixedSize(32, 32)
    ajuda.setAlignment(Qt.AlignCenter)
    ajuda.setPixmap(pixmap("ajuda", "#FFFFFF", 17))
    ajuda.setStyleSheet("border: 1px solid rgba(255,255,255,0.35); border-radius: 16px;")
    ajuda.setToolTip("EucaNutri: apoio à avaliação nutricional de povoamentos de eucalipto.\n"
                     "Os resultados são hipóteses para confirmação no terreno, não diagnósticos.")
    disposicao = QHBoxLayout(barra)
    disposicao.setContentsMargins(20, 0, 0, 0)
    disposicao.setSpacing(10)
    disposicao.addWidget(circulo)
    disposicao.addWidget(nome)
    disposicao.addStretch(1)
    disposicao.addWidget(wifi)
    disposicao.addWidget(rotulo_dados)
    disposicao.addSpacing(8)
    disposicao.addWidget(ajuda)
    disposicao.addSpacing(14)
    minimizar = _botao_janela("—", "botaoJanela", "Minimizar")
    maximizar = _botao_janela("☐", "botaoJanela", "Maximizar / restaurar")
    fechar = _botao_janela("✕", "botaoFechar", "Fechar")
    minimizar.clicked.connect(lambda: barra.window().showMinimized())
    maximizar.clicked.connect(lambda: barra.window().showNormal() if barra.window().isMaximized()
                              else barra.window().showMaximized())
    fechar.clicked.connect(lambda: barra.window().close())
    for botao in (minimizar, maximizar, fechar):
        disposicao.addWidget(botao, 0, Qt.AlignVCenter)
    return barra


class BarraPagina(QFrame):
    """The white bar over each screen: a small context line, the page title, and the connection pill."""

    def __init__(self, parent=None):
        super().__init__(parent, objectName="barraPagina")
        self.setFixedHeight(70)
        self.antetitulo = QLabel(objectName="anteTitulo")
        self.titulo = QLabel(objectName="tituloPagina")
        self.ligacao = QLabel(objectName="ligacao")
        textos = QVBoxLayout()
        textos.setSpacing(1)
        textos.addStretch(1)
        textos.addWidget(self.antetitulo)
        textos.addWidget(self.titulo)
        textos.addStretch(1)
        disposicao = QHBoxLayout(self)
        disposicao.setContentsMargins(28, 0, 28, 0)
        disposicao.addLayout(textos, 1)
        disposicao.addWidget(self.ligacao, 0, Qt.AlignVCenter)

    def definir(self, antetitulo: str, titulo: str) -> None:
        self.antetitulo.setText(antetitulo)
        self.antetitulo.setVisible(bool(antetitulo))
        self.titulo.setText(titulo)

    def definir_ligacao(self, online: bool) -> None:
        self.ligacao.setText("  Ligado" if online else "  Offline")
        self.ligacao.setProperty("offline", not online)
        self.ligacao.style().unpolish(self.ligacao)
        self.ligacao.style().polish(self.ligacao)


def iniciais(nome: str) -> str:
    """'Marta Fernandes' -> 'MF'; an e-mail used as the name -> its first two letters."""
    nome = (nome or "").strip()
    if "@" in nome or " " not in nome:
        letras = [c for c in nome.split("@")[0] if c.isalpha()]
        return "".join(letras[:2]).upper() or "?"
    partes = nome.split()
    return (partes[0][:1] + partes[-1][:1]).upper()


class Perfil(QFrame):
    """Sidebar footer of the design: initials in a green disc, the user's name and role, and a ⋯ menu."""

    def __init__(self, parent=None):
        super().__init__(parent, objectName="perfil")
        self.disco = QLabel(objectName="avatar")
        self.disco.setFixedSize(34, 34)
        self.disco.setAlignment(Qt.AlignCenter)
        self.nome = QLabel(objectName="nomeUtilizador")
        self.papel = QLabel(objectName="papelUtilizador")
        self.menu_botao = QToolButton(objectName="maisPerfil")
        self.menu_botao.setText("•••")
        self.menu_botao.setPopupMode(QToolButton.InstantPopup)
        self.menu_botao.setCursor(Qt.PointingHandCursor)
        self.menu_botao.setFixedWidth(28)
        self.menu = QMenu(self)
        self.menu_botao.setMenu(self.menu)
        textos = QVBoxLayout()
        textos.setSpacing(0)
        textos.addWidget(self.nome)
        textos.addWidget(self.papel)
        linha = QHBoxLayout(self)
        linha.setContentsMargins(14, 12, 6, 12)
        linha.setSpacing(8)
        linha.addWidget(self.disco)
        linha.addLayout(textos, 1)
        linha.addWidget(self.menu_botao)

    def definir(self, nome: str, papel: str) -> None:
        self.disco.setText(iniciais(nome))
        letra = QFont(self.font())
        letra.setPointSizeF(9.5)
        letra.setBold(True)
        from PySide6.QtGui import QFontMetrics
        self.nome.setText(QFontMetrics(letra).elidedText(nome or "Sem sessão", Qt.ElideRight, 116))
        self.nome.setToolTip(nome)
        self.papel.setText(papel)


class JanelaPrincipal(QMainWindow):
    terminar_sessao = Signal()
    pedido_sincronizar = Signal()

    def __init__(self):
        super().__init__()
        # No Windows title bar: the green bar is the title bar, and the window opens maximised.
        self.setWindowFlags(Qt.Window | Qt.FramelessWindowHint)
        self.setWindowTitle("EucaNutri")
        self.resize(1280, 800)
        self._indices: dict[str, int] = {}
        self.ecras: dict[str, QWidget] = {}
        self._linhas: list[str] = []  # sidebar row -> screen name

        self.navegacao = QListWidget(objectName="navegacao")
        self.navegacao.setIconSize(QSize(18, 18))
        self.navegacao.setItemDelegate(DelegadoNavegacao(self.navegacao))
        self.pilha = QStackedWidget()
        self.barra_pagina = BarraPagina()
        self.rotulo_estado = QLabel(objectName="estado")
        self.rotulo_dados = QLabel("Dados ainda não descarregados", objectName="dadosTopo")
        self.navegacao.currentRowChanged.connect(self._linha_escolhida)
        # Clicking the item that is already selected (e.g. back to the home page from a stand) must also switch.
        self.navegacao.itemClicked.connect(lambda item: self._linha_escolhida(self.navegacao.row(item)))
        self.navegacao.currentRowChanged.connect(lambda _: self._pintar_icones())
        self.pilha.currentChanged.connect(lambda _: self.atualizar_barra())

        caixa_lateral = QWidget(objectName="lateral")
        caixa_lateral.setFixedWidth(210)
        caixa_lateral.setAttribute(Qt.WA_StyledBackground, True)
        lateral = QVBoxLayout(caixa_lateral)
        lateral.setContentsMargins(0, 0, 0, 0)
        lateral.setSpacing(0)
        self.perfil = Perfil()
        self.perfil.menu.addAction("Sincronizar agora", self.pedido_sincronizar.emit)
        self.perfil.menu.addSeparator()
        self.perfil.menu.addAction("Terminar sessão", self.terminar_sessao.emit)
        self.perfil.definir("", "")
        self.perfil.hide()
        lateral.addWidget(self.navegacao, 1)
        lateral.addWidget(self.rotulo_estado)
        lateral.addWidget(self.perfil)

        direita = QVBoxLayout()
        direita.setContentsMargins(0, 0, 0, 0)
        direita.setSpacing(0)
        direita.addWidget(self.barra_pagina)
        direita.addWidget(self.pilha, 1)
        self._canto = QSizeGrip(self)  # resize from the bottom-right corner when not maximised
        self._canto.setFixedSize(16, 16)
        corpo = QHBoxLayout()
        corpo.setContentsMargins(0, 0, 0, 0)
        corpo.setSpacing(0)
        corpo.addWidget(caixa_lateral)
        corpo.addLayout(direita, 1)
        tudo = QVBoxLayout()
        tudo.setContentsMargins(0, 0, 0, 0)
        tudo.setSpacing(0)
        tudo.addWidget(_barra_topo(self.rotulo_dados))
        tudo.addLayout(corpo, 1)
        centro = QWidget()
        centro.setLayout(tudo)
        self.setCentralWidget(centro)
        self.definir_estado(True, 0)

    def resizeEvent(self, evento):
        super().resizeEvent(evento)
        self._canto.move(self.width() - 16, self.height() - 16)
        self._canto.setVisible(not self.isMaximized())
        self._canto.raise_()

    def adicionar_ecra(self, nome: str, widget: QWidget, na_navegacao: bool = True) -> None:
        """Screens outside the sidebar (a stand's page, the visit wizard) are opened from other screens."""
        self._indices[nome] = self.pilha.addWidget(widget)
        self.ecras[nome] = widget
        if hasattr(widget, "barra_mudou"):
            widget.barra_mudou.connect(self.atualizar_barra)
        if na_navegacao:
            self._linhas.append(nome)
            self.navegacao.addItem(nome)
            if self.navegacao.currentRow() < 0:
                self.navegacao.setCurrentRow(0)
            self._pintar_icones()
        self.atualizar_barra()

    def atualizar_barra(self) -> None:
        """Page bar text from the current screen: its `antetitulo` and `titulo_pagina` (or its name)."""
        widget = self.pilha.currentWidget()
        if widget is None:
            return
        nome = next((n for n, w in self.ecras.items() if w is widget), "")
        self.barra_pagina.definir(getattr(widget, "antetitulo", ""), getattr(widget, "titulo_pagina", nome))

    def _pintar_icones(self) -> None:
        """Green icon on the active entry, grey on the others (icons are pixmaps, so QSS cannot recolour them)."""
        for linha, nome in enumerate(self._linhas):
            if nome in ICONES:
                cor = VERDE if linha == self.navegacao.currentRow() else CINZA_NAVEGACAO
                self.navegacao.item(linha).setIcon(icone(ICONES[nome], cor))

    def _linha_escolhida(self, linha: int) -> None:
        if 0 <= linha < len(self._linhas):
            self.pilha.setCurrentIndex(self._indices[self._linhas[linha]])

    def mostrar_ecra(self, nome: str) -> None:
        if nome in self._linhas:
            self.navegacao.setCurrentRow(self._linhas.index(nome))
            self._linha_escolhida(self._linhas.index(nome))
        else:
            self.pilha.setCurrentIndex(self._indices[nome])
        self.atualizar_barra()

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

    def definir_utilizador(self, nome: str, papel: str = "Equipa técnica") -> None:
        self.perfil.definir(nome, papel)
        self.perfil.setVisible(bool(nome))

    def definir_estado(self, online: bool, pendentes: int) -> None:
        texto = "● Modo offline disponível" if online else "● Offline"
        if pendentes:
            texto += f" · {pendentes} por enviar"
        self.rotulo_estado.setText(texto)
        self.rotulo_estado.setToolTip("Sem internet: as visitas ficam guardadas e são enviadas na próxima sincronização."
                                      if not online else "")
        self.rotulo_estado.setProperty("offline", not online)
        self.rotulo_estado.style().unpolish(self.rotulo_estado)
        self.rotulo_estado.style().polish(self.rotulo_estado)
        self.barra_pagina.definir_ligacao(online)
        if "Sincronização" in self._linhas:
            self.navegacao.item(self._linhas.index("Sincronização")).setData(CONTADOR, pendentes)
