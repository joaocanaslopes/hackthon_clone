"""Home page (layout from the team's Figma Make design): three KPI cards, then one workspace with the stand map
(drawn, no tiles, works offline) beside the stands to follow, ordered by priority: where the technician stands,
then the stands in deficiency, then healthy ones, then those never analysed."""
import math
from collections.abc import Callable

from PySide6.QtCore import QPointF, QRectF, QSize, Qt, Signal
from PySide6.QtGui import (QColor, QFont, QIcon, QKeySequence, QPainter, QPainterPath, QPen, QPixmap, QPolygonF,
                           QShortcut)
from PySide6.QtWidgets import (QButtonGroup, QComboBox, QFrame, QHBoxLayout, QLabel, QLineEdit, QPushButton,
                               QScrollArea, QSizePolicy, QStackedWidget, QVBoxLayout, QWidget)

from eucanutri_app.dados.armazenamento import Armazenamento
from eucanutri_app.dominio.meus_talhoes import alternar_favorito, favoritos, talhao_onde_estou, talhoes_do_tecnico
from eucanutri_app.dominio.talhao import folha_por_talhao, geometria, resumo_talhao
from eucanutri_app.ui.icones import estrela_cheia, icone as icone_linha, pixmap as pixmap_icone
from eucanutri_app.ui.tema import (AGUA, AMBAR, BORDA, SEM_ANALISE_MAPA, VERDE_ESCURO, BRANCO, CASTANHO, CLAREIRA, COR_ALERTA, COR_BEM, COR_SUAVE, LETRA_TITULO,
                                   MATO, ROXO, ROXO_TINTA, TINTA, TINTA_SEM_DADOS, TINTAS_CLASSE)

CLASSES = ("Muito baixa", "Baixa", "Média", "Alta", "Muito alta")
CURTO = {"Muito baixa": "M. baixa", "Baixa": "Baixa", "Média": "Média", "Alta": "Alta", "Muito alta": "M. alta"}
LEGENDA = ("Classes da última análise foliar (Fabres): Muito baixa · Baixa · Média · Alta · Muito alta.\n"
           "Em carência = Baixa ou Muito baixa.")
TODAS_REGIOES = "Todas as regiões"
MAX_PERCURSO = 30  # more controls than this and the course line stops meaning "the order to visit"

# Row categories, in the order the home page lists them.
CARENCIA, SEM_CARENCIA, SEM_ANALISE = "carencia", "sem_carencia", "sem_analise"
# Map fill per category (ISOM inks: open land asks for attention, thicket is healthy forest).
PREENCHIMENTO = {CARENCIA: "#D95443", SEM_CARENCIA: "#2F9E55", SEM_ANALISE: "#A9A99D"}
FUNDO_MAPA = "#B1AE8A"

# Notices the technician can close for good (kept in the local database).
META_LEGENDA_FECHADA = "inicio_legenda_fechada"
META_AVISO_TODOS_FECHADO = "inicio_aviso_todos_fechado"

_MINUSCULAS = {"de", "da", "do", "das", "dos", "e"}


def _normalizar(texto) -> str:
    import unicodedata

    texto = unicodedata.normalize("NFKD", str(texto or ""))
    return "".join(c for c in texto if not unicodedata.combining(c)).lower()


def nome_propriedade(texto: str | None) -> str:
    """'SENHORA DA RIBEIRA 1' -> 'Senhora da Ribeira 1' (the data comes in capitals)."""
    palavras = str(texto or "").lower().split()
    return " ".join(p if (i and p in _MINUSCULAS) else p[:1].upper() + p[1:] for i, p in enumerate(palavras))


def _letra_titulo(tamanho: float, peso=QFont.DemiBold) -> QFont:
    letra = QFont(LETRA_TITULO)
    letra.setPointSizeF(tamanho)
    letra.setWeight(peso)
    return letra


def icone_estrela(marcada: bool, tamanho: int = 20) -> QIcon:
    """A drawn five-point star: filled course purple when marked, a brown outline otherwise."""
    pixmap = QPixmap(tamanho * 2, tamanho * 2)  # drawn at 2x for sharp edges on high-DPI screens
    pixmap.fill(Qt.transparent)
    pixmap.setDevicePixelRatio(2)
    pintor = QPainter(pixmap)
    pintor.setRenderHint(QPainter.Antialiasing)
    centro, externo, interno = tamanho / 2, tamanho / 2 - 1.5, tamanho / 2 * 0.42
    caminho = QPainterPath()
    for i in range(10):
        raio = externo if i % 2 == 0 else interno
        angulo = -math.pi / 2 + i * math.pi / 5
        ponto = QPointF(centro + raio * math.cos(angulo), centro + raio * math.sin(angulo))
        caminho.moveTo(ponto) if i == 0 else caminho.lineTo(ponto)
    caminho.closeSubpath()
    if marcada:
        pintor.end()
        return estrela_cheia(ROXO, tamanho)
    cor = QColor("#A7B0AD")
    pintor.setPen(QPen(cor, 1.4, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
    pintor.setBrush(cor if marcada else Qt.NoBrush)
    pintor.drawPath(caminho)
    pintor.end()
    return QIcon(pixmap)


def _icone_tracado(tamanho: int, desenhar) -> QIcon:
    pixmap = QPixmap(tamanho * 2, tamanho * 2)
    pixmap.fill(Qt.transparent)
    pixmap.setDevicePixelRatio(2)
    pintor = QPainter(pixmap)
    pintor.setRenderHint(QPainter.Antialiasing)
    pintor.setPen(QPen(QColor(TINTA), 1.6, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
    desenhar(pintor, tamanho)
    pintor.end()
    return QIcon(pixmap)


def icone_seta(tamanho: int = 16) -> QIcon:
    """A drawn back arrow, same stroke as the star."""
    def desenhar(p, t):
        m = t / 2
        p.drawLine(QPointF(3, m), QPointF(t - 3, m))
        p.drawPolyline(QPolygonF([QPointF(m - 1, 4), QPointF(3, m), QPointF(m - 1, t - 4)]))
    return _icone_tracado(tamanho, desenhar)


def icone_fechar(tamanho: int = 12) -> QIcon:
    """A drawn close cross."""
    def desenhar(p, t):
        p.drawLine(QPointF(2, 2), QPointF(t - 2, t - 2))
        p.drawLine(QPointF(t - 2, 2), QPointF(2, t - 2))
    return _icone_tracado(tamanho, desenhar)


class Etiqueta(QLabel):
    """The row's outlined badge: the nutrients in deficiency, or the stand's state."""

    CLASSES = {"aviso": "badgeAviso", "bem": "badgeBem", "neutro": "badge"}

    def __init__(self, texto: str, tom: str, parent=None):
        super().__init__(texto, parent)
        self.setProperty("class", self.CLASSES.get(tom, "badge"))
        self.setToolTip(LEGENDA)


class Controlo(QWidget):
    """The row's priority number in a circle, coloured by the stand's state. Filled green where the technician is."""

    ESTILOS = {  # category -> (fill, outline, text)
        CARENCIA: ("#FFFFFF", "#DF9366", "#A44E25"),
        SEM_CARENCIA: ("#E1F0E7", "#E1F0E7", "#2A664B"),
        SEM_ANALISE: ("#EDF0EE", "#EDF0EE", "#75827D"),
    }

    def __init__(self, parent=None):
        super().__init__(parent)
        self.numero, self.cheio = 0, False
        self.categoria = SEM_ANALISE
        self.setFixedSize(34, 34)
        self.setAttribute(Qt.WA_TranslucentBackground)

    def definir(self, numero: int, cheio: bool = False) -> None:
        self.numero, self.cheio = numero, cheio
        self.update()

    def paintEvent(self, _evento):
        fundo, contorno, texto = self.ESTILOS[self.categoria]
        if self.cheio:
            fundo, contorno, texto = ROXO, ROXO, BRANCO
        pintor = QPainter(self)
        pintor.setRenderHint(QPainter.Antialiasing)
        pintor.setPen(QPen(QColor(contorno), 1.2))
        pintor.setBrush(QColor(fundo))
        pintor.drawEllipse(QRectF(1.5, 1.5, 31, 31))
        pintor.setPen(QColor(texto))
        pintor.setFont(_letra_titulo(8, QFont.Bold))
        pintor.drawText(QRectF(1.5, 1.5, 31, 31), Qt.AlignCenter, f"{self.numero:02d}" if self.numero else "")


class Severidade(QWidget):
    """Four fixed cells N · P · K · B: the fill grows stronger the further a class is from "Média",
    so a deficient stand reads at a glance without reading the words."""

    LARGURA, MINIMA, ALTURA, ESPACO = 52, 42, 36, 3  # cell width: preferred, smallest that still fits "M. baixa"

    def __init__(self, medicoes, parent=None):
        super().__init__(parent)
        self._celulas = [(m.nutriente, m.classe if m.valor is not None else None) for m in medicoes]
        n = max(len(self._celulas), 1)
        self.setMinimumWidth(n * (self.MINIMA + self.ESPACO) - self.ESPACO)
        self.setMaximumWidth(n * (self.LARGURA + self.ESPACO) - self.ESPACO)
        self.setFixedHeight(self.ALTURA)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        self.setToolTip(LEGENDA)
        self.setAttribute(Qt.WA_TranslucentBackground)

    def paintEvent(self, _evento):
        pintor = QPainter(self)
        pintor.setRenderHint(QPainter.Antialiasing)
        letra = _letra_titulo(self.font().pointSizeF() + 1.5, QFont.Bold)
        classe_fonte = _letra_titulo(max(7.5, self.font().pointSizeF() - 1), QFont.Medium)
        n = max(len(self._celulas), 1)
        largura = (self.width() - (n - 1) * self.ESPACO) / n
        for i, (nutriente, classe) in enumerate(self._celulas):
            fundo, texto = TINTAS_CLASSE.get(classe, TINTA_SEM_DADOS)
            caixa = QRectF(i * (largura + self.ESPACO), 0, largura, self.ALTURA)
            pintor.fillRect(caixa, QColor(fundo))
            pintor.setPen(QColor(texto))
            pintor.setFont(letra)
            pintor.drawText(caixa.adjusted(0, 1, 0, -caixa.height() / 2 + 2), Qt.AlignCenter, nutriente)
            pintor.setFont(classe_fonte)
            pintor.drawText(caixa.adjusted(0, caixa.height() / 2 - 1, 0, -2), Qt.AlignCenter,
                            CURTO.get(classe, "sem dados"))


class CartaoTalhao(QFrame):
    """One row of the control list: control number, stand, class cells, state."""

    aberto = Signal(str)
    apontado = Signal(str)  # hovered or focused: the map rings the same control

    def __init__(self, armazenamento: Armazenamento, parcela: dict, marcado: bool, atribuido: bool, aqui: bool = False,
                 folha: tuple | None = None):
        super().__init__(objectName="linhaControlo")
        self._arm = armazenamento
        self.id_parcela = parcela["id_parcela"]
        self.geom = parcela.get("geom")
        self.texto_nome = " · ".join(str(x) for x in (nome_propriedade(parcela.get("dcr_ext_14")), parcela.get("cod_talhao")) if x)
        self.aqui = aqui
        self.regiao = str(parcela.get("regiao") or "")
        self.area_ha = float(parcela.get("area_ha") or 0)
        self.texto_procura = " ".join(_normalizar(parcela.get(c)) for c in ("dcr_ext_14", "cod_talhao", "regiao"))
        self.setCursor(Qt.PointingHandCursor)
        self.setFocusPolicy(Qt.StrongFocus)  # Tab reaches the row; Enter or Space opens it
        self.setAttribute(Qt.WA_StyledBackground, True)
        if folha is None:
            resumo = resumo_talhao(armazenamento, self.id_parcela)
            folha = (resumo.folha, resumo.carencias_folha)
        medicoes, carencias = folha
        self.n_carencias = len(carencias or [])

        self.controlo = Controlo()
        nome = QLabel(nome_propriedade(parcela.get("dcr_ext_14")) or self.id_parcela)
        nome.setStyleSheet("font-weight: 700; font-size: 10pt; background: transparent;")
        etiquetas = [str(parcela.get("cod_talhao") or ""), self.regiao]
        if self.area_ha:
            etiquetas.append(f"{self.area_ha:.1f} ha".replace(".", ","))
        if atribuido:
            etiquetas.append("atribuído")
        subtitulo = QLabel(" · ".join(e for e in etiquetas if e))
        subtitulo.setProperty("class", "pequeno")
        detalhes = []
        if parcela.get("clone"):
            detalhes.append(str(parcela["clone"]))
        if parcela.get("idade"):
            detalhes.append(f"{float(parcela['idade']):.0f} anos")
        self._detalhe = QLabel(" · ".join(detalhes))
        self._detalhe.setProperty("class", "pequeno")
        self._detalhe.setVisible(bool(detalhes))

        self.botao_estrela = QPushButton()
        self.botao_estrela.setFlat(True)
        self.botao_estrela.setFixedSize(30, 30)
        self.botao_estrela.setIconSize(QSize(18, 18))
        self.botao_estrela.setStyleSheet("QPushButton { border: none; background: transparent; padding: 0; }"
                                         f"QPushButton:focus {{ border: 2px solid {ROXO}; }}")
        self.botao_estrela.clicked.connect(self._alternar)
        self._mostrar_estrela(marcado)

        analisado = any(m.valor is not None for m in medicoes)
        if analisado:
            linhas = [f"{m.nutriente} {m.classe or 'sem dados'}" for m in medicoes]
            if carencias:
                self.categoria = CARENCIA
                self.etiqueta = Etiqueta(f"Carência: {' + '.join(carencias)}", "aviso")
            else:
                self.categoria = SEM_CARENCIA
                self.etiqueta = Etiqueta("Sem carências", "bem")
        else:
            linhas = []
            self.categoria = SEM_ANALISE
            self.etiqueta = Etiqueta("Sem análise", "neutro")
        self.controlo.categoria = self.categoria
        self._resumo = " · ".join(linhas)  # the classes as text: tag tooltip and texto()
        if self._resumo:
            self.etiqueta.setToolTip(f"Última análise foliar: {self._resumo}")
        self._aqui = QLabel("Está aqui" if aqui else "")
        self._aqui.setStyleSheet(f"color: {ROXO}; font-weight: 600; background: transparent;")
        self._aqui.setVisible(aqui)

        textos = QVBoxLayout()
        textos.setSpacing(2)
        textos.addWidget(nome)
        textos.addWidget(subtitulo)
        textos.addWidget(self._aqui)
        marcas = QVBoxLayout()
        marcas.setSpacing(3)
        marcas.addWidget(self.etiqueta, 0, Qt.AlignLeft)
        marcas.addWidget(self._detalhe, 0, Qt.AlignLeft)
        caixa_marcas = QWidget(objectName="transparente")
        caixa_marcas.setLayout(marcas)
        marcas.setContentsMargins(0, 0, 0, 0)
        caixa_marcas.setFixedWidth(150)
        seta = QLabel()
        seta.setPixmap(pixmap_icone("chevron", "#9CA7A3", 16))
        corpo = QHBoxLayout(self)
        corpo.setContentsMargins(2, 11, 4, 11)
        corpo.setSpacing(12)
        corpo.addWidget(self.controlo, 0, Qt.AlignVCenter)
        corpo.addLayout(textos, 1)
        corpo.addWidget(caixa_marcas, 0, Qt.AlignVCenter)
        corpo.addWidget(self.botao_estrela, 0, Qt.AlignVCenter)
        corpo.addWidget(seta, 0, Qt.AlignVCenter)

    def _mostrar_estrela(self, marcado: bool) -> None:
        self.botao_estrela.setIcon(icone_estrela(marcado))
        self.botao_estrela.setToolTip("Tirar dos meus talhões" if marcado else "Marcar como meu talhão")
        self.botao_estrela.setAccessibleName(self.botao_estrela.toolTip())

    def _alternar(self) -> None:
        self._mostrar_estrela(alternar_favorito(self._arm, self.id_parcela))

    def texto(self) -> str:
        from PySide6.QtGui import QTextDocument

        documento = QTextDocument()
        documento.setHtml(self._aqui.text() + "<br>" + self.etiqueta.text())
        return "\n".join(t for t in (self._resumo, documento.toPlainText()) if t)

    def keyPressEvent(self, evento):
        if evento.key() in (Qt.Key_Return, Qt.Key_Enter, Qt.Key_Space):
            self.aberto.emit(self.id_parcela)
            return
        super().keyPressEvent(evento)

    def mouseReleaseEvent(self, evento):
        if evento.button() == Qt.LeftButton:
            self.aberto.emit(self.id_parcela)
        super().mouseReleaseEvent(evento)

    def enterEvent(self, evento):
        self.apontado.emit(self.id_parcela)
        super().enterEvent(evento)

    def focusInEvent(self, evento):
        self.apontado.emit(self.id_parcela)
        super().focusInEvent(evento)


class MapaPercurso(QWidget):
    """The course map: stand outlines in their metric shape (EPSG:3763), filled by state, with purple controls joined
    in worklist order. Drawn with QPainter, so it needs no tiles and no network."""

    escolhido = Signal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumSize(360, 360)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.setMouseTracking(True)
        self._formas: dict[str, object] = {}  # id -> shapely geometry (cached across updates)
        self._itens: list[tuple[str, int, str, bool]] = []  # (id, number, category, here)
        self._apontado: str | None = None
        self._centros: dict[str, QPointF] = {}
        self.titulo, self.detalhe = "", ""
        self.setCursor(Qt.ArrowCursor)

    def definir(self, cartoes: list[CartaoTalhao], titulo: str, detalhe: str) -> None:
        for cartao in cartoes:
            if cartao.id_parcela not in self._formas:
                try:
                    self._formas[cartao.id_parcela] = geometria(cartao.geom) if cartao.geom else None
                except Exception:
                    self._formas[cartao.id_parcela] = None
        self._itens = [(c.id_parcela, c.controlo.numero, c.categoria, c.aqui) for c in cartoes]
        self.titulo, self.detalhe = titulo, detalhe
        self.update()

    def apontar(self, id_parcela: str | None) -> None:
        if id_parcela != self._apontado:
            self._apontado = id_parcela
            self.update()

    def _enquadramento(self, formas) -> tuple[float, float, float, float]:
        x0 = min(f.bounds[0] for f in formas)
        y0 = min(f.bounds[1] for f in formas)
        x1 = max(f.bounds[2] for f in formas)
        y1 = max(f.bounds[3] for f in formas)
        lado = max(x1 - x0, y1 - y0, 600.0)  # never zoom past ~600 m across, one stand still reads as a shape
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        return cx - lado / 2, cy - lado / 2, cx + lado / 2, cy + lado / 2

    def paintEvent(self, _evento):
        pintor = QPainter(self)
        pintor.setRenderHint(QPainter.Antialiasing)
        recorte = QPainterPath()
        recorte.addRoundedRect(QRectF(self.rect()), 6, 6)
        pintor.setClipPath(recorte)
        pintor.fillRect(self.rect(), QColor(FUNDO_MAPA))
        pintor.setPen(QPen(QColor(0, 0, 0, 16), 3))
        for x in range(-self.height(), self.width(), 18):  # plantation rows, at an angle
            pintor.drawLine(QPointF(x, self.height()), QPointF(x + self.height() * 0.53, 0))
        validos = [(i, n, cat, aqui, self._formas.get(i)) for i, n, cat, aqui in self._itens]
        validos = [v for v in validos if v[4] is not None and not v[4].is_empty]
        self._centros = {}
        if validos:
            self._desenhar_talhoes(pintor, validos)
        self._desenhar_legenda(pintor)
        pintor.setClipping(False)
        pintor.setPen(QPen(QColor(BORDA), 1))
        pintor.setBrush(Qt.NoBrush)
        pintor.drawRoundedRect(QRectF(self.rect()).adjusted(0.5, 0.5, -0.5, -0.5), 6, 6)

    def _desenhar_talhoes(self, pintor: QPainter, validos) -> None:
        margem = 56
        x0, y0, x1, y1 = self._enquadramento([v[4] for v in validos])
        util = QRectF(self.rect()).adjusted(margem - 20, margem - 20, -margem + 20, -margem - 10)
        escala = min(util.width() / (x1 - x0), util.height() / (y1 - y0))
        ox = util.left() + (util.width() - (x1 - x0) * escala) / 2
        oy = util.top() + (util.height() - (y1 - y0) * escala) / 2

        def ponto(x, y):
            return QPointF(ox + (x - x0) * escala, oy + (y1 - y) * escala)

        for id_parcela, _numero, categoria, _aqui, forma in validos:
            centro = forma.representative_point()
            self._centros[id_parcela] = ponto(centro.x, centro.y)
            caminho = QPainterPath()
            for poligono in getattr(forma, "geoms", [forma]):
                caminho.addPolygon(QPolygonF([ponto(x, y) for x, y in poligono.exterior.coords]))
            caixa = caminho.boundingRect()
            cor = QColor(PREENCHIMENTO[categoria])
            if max(caixa.width(), caixa.height()) < 8:  # too small to read as a shape at this scale: a marker
                c = self._centros[id_parcela]
                caminho = QPainterPath()
                caminho.addRect(QRectF(c.x() - 4, c.y() - 4, 8, 8))
            cor.setAlphaF(0.88)
            pintor.setBrush(cor)
            destacado = id_parcela == self._apontado
            pintor.setPen(QPen(QColor(BRANCO) if not destacado else QColor("#FFF6D8"), 4 if destacado else 1.6))
            pintor.drawPath(caminho)

        # Where the technician stands, and the hovered stand: a dark pin, as in the design's detail map.
        for id_parcela, _numero, _categoria, aqui, _forma in validos:
            if aqui or id_parcela == self._apontado:
                c = self._centros[id_parcela]
                pintor.setPen(QPen(QColor(BRANCO), 3))
                pintor.setBrush(QColor("#173F35"))
                pintor.drawEllipse(c, 10, 10)
                pintor.setPen(Qt.NoPen)
                pintor.setBrush(QColor(BRANCO))
                pintor.drawEllipse(c, 3, 3)
        self._desenhar_escala(pintor, escala)

    def _desenhar_escala(self, pintor: QPainter, escala: float) -> None:
        """Metric scale bar, bottom right, rounded to 1-2-5 steps."""
        alvo = 120 / escala  # metres in ~120 px
        base = 10 ** math.floor(math.log10(alvo))
        metros = max((m for m in (base, 2 * base, 5 * base) if m <= alvo), default=base)
        largura = metros * escala
        x1 = self.width() - 20
        y = self.height() - 22
        fundo = QRectF(x1 - largura - 10, y - 26, largura + 20, 34)
        pintor.setPen(Qt.NoPen)
        pintor.setBrush(QColor(255, 255, 255, 235))
        pintor.drawRoundedRect(fundo, 5, 5)
        pintor.setPen(QPen(QColor(TINTA), 2))
        pintor.drawLine(QPointF(x1 - largura, y), QPointF(x1, y))
        pintor.drawLine(QPointF(x1 - largura, y - 5), QPointF(x1 - largura, y + 1))
        pintor.drawLine(QPointF(x1, y - 5), QPointF(x1, y + 1))
        pintor.setFont(_letra_titulo(8, QFont.DemiBold))
        texto = f"{metros / 1000:g} km" if metros >= 1000 else f"{metros:g} m"
        pintor.drawText(QRectF(x1 - largura - 10, y - 24, largura + 20, 16), Qt.AlignCenter, texto)

    def _desenhar_titulo(self, pintor: QPainter) -> None:
        if not self.titulo:
            return
        letra, detalhe = _letra_titulo(17, QFont.Bold), _letra_titulo(10.5, QFont.Medium)
        pintor.setFont(letra)
        largura = max(pintor.fontMetrics().horizontalAdvance(self.titulo), 160) + 28
        pintor.setFont(detalhe)
        largura = max(largura, pintor.fontMetrics().horizontalAdvance(self.detalhe) + 28)
        caixa = QRectF(14, 14, largura, 60)
        pintor.setPen(QPen(QColor(BORDA), 1))
        pintor.setBrush(QColor(BRANCO))
        pintor.drawRoundedRect(caixa, 5, 5)
        pintor.setPen(QColor(VERDE_ESCURO))
        pintor.setFont(letra)
        pintor.drawText(caixa.adjusted(14, 8, -14, -28), Qt.AlignLeft | Qt.AlignVCenter, self.titulo)
        pintor.setPen(QColor(COR_SUAVE))
        pintor.setFont(detalhe)
        pintor.drawText(caixa.adjusted(14, 32, -14, -8), Qt.AlignLeft | Qt.AlignVCenter, self.detalhe)

    def _desenhar_legenda(self, pintor: QPainter) -> None:
        """One line, bottom left, on white: the three states."""
        linhas = [(PREENCHIMENTO[CARENCIA], "Em carência"), (PREENCHIMENTO[SEM_CARENCIA], "Sem carências"),
                  (PREENCHIMENTO[SEM_ANALISE], "Sem análise")]
        pintor.setFont(_letra_titulo(8, QFont.Medium))
        metricas = pintor.fontMetrics()
        largura = sum(metricas.horizontalAdvance(t) + 26 for _c, t in linhas) + 10
        caixa = QRectF(12, self.height() - 12 - 28, largura, 28)
        pintor.setPen(Qt.NoPen)
        pintor.setBrush(QColor(BRANCO))
        pintor.drawRoundedRect(caixa, 5, 5)
        x = caixa.left() + 10
        for cor, texto in linhas:
            pintor.setBrush(QColor(cor))
            pintor.setPen(Qt.NoPen)
            pintor.drawRoundedRect(QRectF(x, caixa.center().y() - 4.5, 9, 9), 2, 2)
            pintor.setPen(QColor(TINTA))
            pintor.drawText(QRectF(x + 14, caixa.top(), metricas.horizontalAdvance(texto) + 4, caixa.height()),
                            Qt.AlignLeft | Qt.AlignVCenter, texto)
            x += metricas.horizontalAdvance(texto) + 26

    def _mais_proximo(self, posicao: QPointF) -> str | None:
        melhor, distancia = None, 18.0
        for id_parcela, centro in self._centros.items():
            d = math.hypot(centro.x() - posicao.x(), centro.y() - posicao.y())
            if d < distancia:
                melhor, distancia = id_parcela, d
        return melhor

    def mouseMoveEvent(self, evento):
        alvo = self._mais_proximo(evento.position())
        self.setCursor(Qt.PointingHandCursor if alvo else Qt.ArrowCursor)
        self.setToolTip("Abrir este talhão" if alvo else "")
        super().mouseMoveEvent(evento)

    def mouseReleaseEvent(self, evento):
        alvo = self._mais_proximo(evento.position())
        if evento.button() == Qt.LeftButton and alvo:
            self.escolhido.emit(alvo)
        super().mouseReleaseEvent(evento)


class _Aviso(QFrame):
    """A one-line notice with a close button; closed notices stay closed (kept in the local database)."""

    def __init__(self, armazenamento: Armazenamento, chave: str | None, texto: str, parent=None):
        super().__init__(parent, objectName="aviso")
        self._arm, self._chave = armazenamento, chave
        self.rotulo = QLabel(texto)
        self.rotulo.setTextFormat(Qt.RichText)
        self.rotulo.setWordWrap(True)
        self.rotulo.setStyleSheet("background: transparent;")
        disposicao = QHBoxLayout(self)
        disposicao.setContentsMargins(12, 6, 6, 6)
        disposicao.addWidget(self.rotulo, 1)
        if chave:
            fechar = QPushButton(objectName="fecharAviso")
            fechar.setIcon(icone_fechar())
            fechar.setFixedSize(26, 26)
            fechar.setToolTip("Fechar este aviso")
            fechar.setAccessibleName("Fechar este aviso")
            fechar.clicked.connect(self.fechar)
            disposicao.addWidget(fechar, 0, Qt.AlignTop)

    def fechado(self) -> bool:
        return bool(self._chave) and self._arm.meta(self._chave) == "1"

    def fechar(self) -> None:
        self._arm.definir_meta(self._chave, "1")
        self.hide()


def _legenda_html() -> str:
    celulas = []
    for classe in CLASSES:
        fundo, texto = TINTAS_CLASSE[classe]
        celulas.append(f"<span style='background:{fundo}; color:{texto}; font-weight:600'>&nbsp;{classe}&nbsp;</span>")
    return ("Classes da última análise foliar (Fabres): " + "&nbsp; ".join(celulas)
            + f"&nbsp;&nbsp; <span style='color:{COR_SUAVE}'>Em carência = Baixa ou Muito baixa.</span>")


def _data_de_hoje() -> str:
    """'Segunda-feira, 7 de dezembro' (the design's page bar line), without depending on the system locale."""
    from datetime import date

    dias = ("Segunda-feira", "Terça-feira", "Quarta-feira", "Quinta-feira", "Sexta-feira", "Sábado", "Domingo")
    meses = ("janeiro", "fevereiro", "março", "abril", "maio", "junho", "julho", "agosto", "setembro", "outubro",
             "novembro", "dezembro")
    hoje = date.today()
    return f"{dias[hoje.weekday()]}, {hoje.day} de {meses[hoje.month - 1]}"


class EcraInicio(QWidget):
    def __init__(self, armazenamento: Armazenamento, ao_abrir: Callable[[str], None], com_satelite: bool = False,
                 online: Callable[[], bool] = lambda: True):
        super().__init__()
        self._arm, self._ao_abrir, self._online = armazenamento, ao_abrir, online
        self._visiveis: list = []
        self._geo_satelite: dict[str, dict] = {}
        self._posicao: tuple[float, float] | None = None
        self.cartoes: dict[str, CartaoTalhao] = {}  # in worklist order
        self.destaque: CartaoTalhao | None = None
        self.mostra_todos = False  # True when nothing is assigned or starred, so every stand shows
        self._categoria: str | None = None  # None = all
        self._centros_m: dict[str, tuple[float, float] | None] = {}  # stand inner points in metres, for the route

        self.titulo_pagina = "Visão geral dos talhões"
        self.antetitulo = _data_de_hoje()
        self.kpis = {chave: self._kpi(nome, icone_kpi, cor) for chave, nome, icone_kpi, cor in (
            ("total", "Total de talhões", "mapa", "#2E9E57"), ("carencia", "Em carência", "alerta", AMBAR),
            ("area", "Área em carência", "atividade", "#A34D32"))}
        self.subtitulo = QLabel()
        self.subtitulo.setProperty("class", "pequeno")
        self.aviso_todos = _Aviso(armazenamento, META_AVISO_TODOS_FECHADO,
                                  "Ainda não tem talhões atribuídos, por isso aparecem todos. "
                                  "Marque os seus com a estrela para ver só esses.")
        self.aviso_local = _Aviso(armazenamento, None,
                                  "Localização indisponível: o talhão onde está não é destacado. "
                                  "Ative a localização do Windows para o ver primeiro.")
        self.aviso_local.hide()

        self.procura = QLineEdit(placeholderText="Pesquisar talhão ou propriedade (Ctrl+F)")
        self.procura.setClearButtonEnabled(True)
        self.procura.textChanged.connect(self._filtrar)
        QShortcut(QKeySequence.Find, self, activated=lambda: (self.procura.setFocus(), self.procura.selectAll()))
        self.regiao = QComboBox()
        self.regiao.setMinimumWidth(170)
        self.regiao.setAccessibleName("Região")
        self.regiao.currentTextChanged.connect(lambda _: self._filtrar(self.procura.text()))

        # Counts that double as filters: the stands in deficiency are what a technician looks for first.
        self.filtros: dict[str | None, QPushButton] = {}
        grupo = QButtonGroup(self)
        barra_filtros = QHBoxLayout()
        barra_filtros.setSpacing(6)
        for categoria in (None, CARENCIA, SEM_CARENCIA, SEM_ANALISE):
            botao = QPushButton(checkable=True)
            botao.setProperty("class", "filtro")
            botao.clicked.connect(lambda _=False, c=categoria: self._escolher_categoria(c))
            grupo.addButton(botao)
            barra_filtros.addWidget(botao)
            self.filtros[categoria] = botao
        self.filtros[None].setChecked(True)
        barra_filtros.addStretch(1)
        self._barra_filtros = barra_filtros

        # "Estado dos talhões": an outlined round icon, the heading and the one-line summary of the list.
        cabecalho = QHBoxLayout()
        cabecalho.setSpacing(11)
        circulo = QLabel()
        circulo.setFixedSize(38, 38)
        circulo.setAlignment(Qt.AlignCenter)
        circulo.setPixmap(pixmap_icone("atividade", "#2E9E57", 19))
        circulo.setStyleSheet("border: 1px solid #ADD6BA; border-radius: 19px;")
        estado = QLabel("Estado dos talhões")
        estado.setStyleSheet(f"color: {VERDE_ESCURO}; font-size: 11.5pt; font-weight: 700;")
        nomes = QVBoxLayout()
        nomes.setSpacing(0)
        nomes.addWidget(estado)
        nomes.addWidget(self.subtitulo)
        cabecalho.addWidget(circulo)
        cabecalho.addLayout(nomes, 1)

        self.mapa = MapaPercurso()
        self.mapa.escolhido.connect(self._ao_abrir)
        self.pilha_mapa = QStackedWidget()
        self.pilha_mapa.addWidget(self.mapa)
        self.satelite = None
        self.botoes_mapa: dict[int, QPushButton] = {}
        vistas = QHBoxLayout()
        vistas.setSpacing(4)
        if com_satelite:
            from eucanutri_app.ui.mapa import MapaTalhao

            self.satelite = MapaTalhao()
            self.satelite.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Ignored)  # keep the column split as is
            self.satelite.escolhido.connect(self._ao_abrir)
            self.pilha_mapa.addWidget(self.satelite)
            grupo_vistas = QButtonGroup(self)
            for indice, nome in ((0, "Mapa"), (1, "Satélite")):
                botao = QPushButton(nome, checkable=True)
                botao.setProperty("class", "filtro")
                botao.clicked.connect(lambda _=False, i=indice: self._mostrar_vista(i))
                grupo_vistas.addButton(botao)
                vistas.addWidget(botao)
                self.botoes_mapa[indice] = botao
            self.botoes_mapa[0].setChecked(True)

        self._lista = QVBoxLayout()
        self._lista.setSpacing(0)
        self._lista.setContentsMargins(0, 0, 0, 0)
        self._lista.setAlignment(Qt.AlignTop)
        self._conteudo = conteudo = QWidget()
        conteudo.setObjectName("conteudoInicio")
        conteudo.setStyleSheet(f"QWidget#conteudoInicio {{ background: {BRANCO}; }}"
                               f"QFrame#linhaControlo {{ background: {BRANCO}; border: none; border-bottom: 1px solid #E8EDEA; }}"
                               f"QFrame#linhaControlo QLabel {{ background: transparent; }}"
                               f"QFrame#linhaControlo:hover {{ background: #FAFBF9; }}"
                               f"QFrame#linhaControlo:focus {{ border: 2px solid {ROXO}; border-radius: 6px; }}")
        conteudo.setLayout(self._lista)
        self._rolar = QScrollArea()
        self._rolar.setWidgetResizable(True)
        self._rolar.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self._rolar.setWidget(conteudo)

        cabeca_lista = QLabel("Talhões a acompanhar")
        cabeca_lista.setStyleSheet(f"color: {VERDE_ESCURO}; font-size: 13pt; font-weight: 700;")
        self.vazio = QLabel("Nenhum talhão corresponde à procura. Apague o texto ou escolha «Todos».")
        self.vazio.setProperty("class", "suave")
        self.vazio.setWordWrap(True)
        self.vazio.setAlignment(Qt.AlignHCenter | Qt.AlignTop)
        self.vazio.setContentsMargins(24, 24, 24, 24)
        self.vazio.hide()
        self._rolar.setFrameShape(QFrame.NoFrame)
        self._rolar.setStyleSheet("QScrollArea { border: none; border-top: 1px solid #DFE5E1; background: white; }")
        prioridade = QLabel("ORDENADOS POR PRIORIDADE")
        prioridade.setProperty("class", "eyebrow")
        coluna = QWidget(objectName="transparente")
        disposicao_coluna = QVBoxLayout(coluna)
        disposicao_coluna.setContentsMargins(22, 20, 22, 8)
        disposicao_coluna.setSpacing(2)
        disposicao_coluna.addWidget(prioridade)
        disposicao_coluna.addWidget(cabeca_lista)
        disposicao_coluna.addSpacing(8)
        disposicao_coluna.addWidget(self.vazio)
        disposicao_coluna.addWidget(self._rolar, 1)

        # Left column of the workspace: search and region, the filter pills, the map.
        coluna_mapa = QFrame(objectName="colunaMapa")
        coluna_mapa.setStyleSheet("QFrame#colunaMapa { background: white; border: none; border-right: 1px solid #DFE5E1;"
                                  " border-top-left-radius: 7px; border-bottom-left-radius: 7px; }")
        ferramentas = QHBoxLayout()
        ferramentas.setSpacing(9)
        ferramentas.addWidget(self.procura, 1)
        ferramentas.addWidget(self.regiao)
        disposicao_mapa = QVBoxLayout(coluna_mapa)
        disposicao_mapa.setContentsMargins(18, 18, 18, 18)
        disposicao_mapa.setSpacing(12)
        disposicao_mapa.addLayout(ferramentas)
        disposicao_mapa.addLayout(barra_filtros)
        if self.botoes_mapa:
            barra_filtros.addLayout(vistas)
        disposicao_mapa.addWidget(self.pilha_mapa, 1)

        area = QFrame(objectName="areaTrabalho")
        disposicao_area = QHBoxLayout(area)
        disposicao_area.setContentsMargins(1, 1, 1, 1)
        disposicao_area.setSpacing(0)
        disposicao_area.addWidget(coluna_mapa, 93)
        disposicao_area.addWidget(coluna, 107)

        disposicao = QVBoxLayout(self)
        disposicao.setContentsMargins(28, 22, 28, 22)
        disposicao.setSpacing(13)
        disposicao.addLayout(cabecalho)
        for aviso in (self.aviso_todos, self.aviso_local):
            disposicao.addWidget(aviso)
        linha_kpis = QHBoxLayout()
        linha_kpis.setSpacing(12)
        for caixa, _valor, _nota in self.kpis.values():
            linha_kpis.addWidget(caixa, 1)
        disposicao.addLayout(linha_kpis)
        disposicao.addWidget(area, 1)
        self.atualizar()

    @staticmethod
    def _kpi(nome: str, forma: str, cor: str):
        from eucanutri_app.ui.cartoes import cartao_kpi

        return cartao_kpi(nome, forma, cor)

    def _atualizar_kpis(self) -> None:
        todos = list(self.cartoes.values())
        area = sum(c.area_ha for c in todos)
        carencia = [c for c in todos if c.categoria == CARENCIA]
        area_carencia = sum(c.area_ha for c in carencia)

        def num(x, casas=1):
            return f"{x:,.{casas}f}".replace(",", " ").replace(".", ",")

        self.kpis["total"][1].setText(str(len(todos)))
        self.kpis["total"][2].setText(f"{num(area)} ha")
        self.kpis["carencia"][1].setText(str(len(carencia)))
        self.kpis["carencia"][2].setText(f"{round(100 * len(carencia) / len(todos)) if todos else 0}% do total")
        self.kpis["area"][1].setText(f"{num(area_carencia)} ha")
        self.kpis["area"][2].setText(f"{num(100 * area_carencia / area if area else 0)}% da área")

    def definir_posicao(self, lat: float, lon: float) -> None:
        self._posicao = (lat, lon)
        self.aviso_local.hide()
        self.atualizar()

    def localizacao_indisponivel(self) -> None:
        """Windows gave no position: say so, so a missing "Está aqui" is not mistaken for "not in a stand"."""
        if self._posicao is None:
            self.aviso_local.show()

    def atualizar(self) -> None:
        for cartao in self.cartoes.values():
            self._lista.removeWidget(cartao)
            cartao.deleteLater()
        self.destaque = None
        inicio = talhoes_do_tecnico(self._arm)
        self.mostra_todos = inicio.todos
        self.aviso_todos.setVisible(inicio.todos and not self.aviso_todos.fechado())
        aqui = talhao_onde_estou(self._arm, *self._posicao) if self._posicao else None
        talhoes = inicio.talhoes
        if aqui and all(p["id_parcela"] != aqui["id_parcela"] for p in talhoes):
            talhoes = [aqui] + talhoes  # where the technician is standing shows even if it is not one of theirs
        marcados = favoritos(self._arm)
        folhas = folha_por_talhao(self._arm)
        cartoes = []
        for parcela in talhoes:
            id_parcela = parcela["id_parcela"]
            esta_aqui = aqui is not None and id_parcela == aqui["id_parcela"]
            cartao = CartaoTalhao(self._arm, parcela, id_parcela in marcados, id_parcela in inicio.atribuidos,
                                  esta_aqui, folhas.get(id_parcela))
            cartao.setParent(self._conteudo)  # never a top-level window, even before it is placed
            cartao.aberto.connect(self._ao_abrir)
            cartao.apontado.connect(self.mapa.apontar)
            cartoes.append(cartao)
            if esta_aqui:
                self.destaque = cartao
        # Worklist order: where I am, then most nutrients in deficiency, then healthy, then never analysed.
        # sorted() is stable, so the technician's own order (assigned, starred) is kept within each group.
        grupo = {CARENCIA: 0, SEM_CARENCIA: 1, SEM_ANALISE: 2}
        cartoes.sort(key=lambda c: (c is not self.destaque, grupo[c.categoria], -c.n_carencias))
        self.cartoes = {c.id_parcela: c for c in cartoes}
        self._atualizar_regioes()
        self._atualizar_filtros()
        self._atualizar_kpis()
        self._filtrar(self.procura.text())

    def _atualizar_regioes(self) -> None:
        atual = self.regiao.currentText() or TODAS_REGIOES
        regioes = sorted({c.regiao for c in self.cartoes.values() if c.regiao})
        self.regiao.blockSignals(True)
        self.regiao.clear()
        self.regiao.addItems([TODAS_REGIOES, *regioes])
        self.regiao.setCurrentText(atual if atual in regioes else TODAS_REGIOES)
        self.regiao.blockSignals(False)
        self.regiao.setVisible(len(regioes) > 1)

    def _atualizar_filtros(self) -> None:
        contagem = {c: sum(1 for x in self.cartoes.values() if x.categoria == c)
                    for c in (CARENCIA, SEM_CARENCIA, SEM_ANALISE)}
        rotulos = {None: f"Todos  {len(self.cartoes)}", CARENCIA: f"Em carência  {contagem[CARENCIA]}",
                   SEM_CARENCIA: f"Sem carências  {contagem[SEM_CARENCIA]}",
                   SEM_ANALISE: f"Sem análise  {contagem[SEM_ANALISE]}"}
        for categoria, botao in self.filtros.items():
            botao.setText(rotulos[categoria])
            botao.setVisible(categoria is None or contagem[categoria] > 0)
        if self._categoria is not None and not contagem[self._categoria]:
            self._categoria = None
            self.filtros[None].setChecked(True)

    def _centro(self, cartao: CartaoTalhao):
        """The stand's inner point in EPSG:3763 metres (cached), or None without geometry."""
        if cartao.id_parcela not in self._centros_m:
            try:
                forma = geometria(cartao.geom) if cartao.geom else None
                ponto = forma.representative_point() if forma is not None and not forma.is_empty else None
            except Exception:
                ponto = None
            self._centros_m[cartao.id_parcela] = (ponto.x, ponto.y) if ponto is not None else None
        return self._centros_m[cartao.id_parcela]

    def _ordem_de_visita(self, cartoes: list[CartaoTalhao]) -> tuple[list[CartaoTalhao], float | None]:
        """A short list becomes a route: start at the top of the worklist (where the technician is, or the most
        deficient stand) and always go to the nearest stand not yet visited. Returns the route and its straight-line
        length in km. Stands without geometry keep their worklist place at the end."""
        com = [c for c in cartoes if self._centro(c)]
        sem = [c for c in cartoes if not self._centro(c)]
        if len(com) < 2:
            return cartoes, None
        rota, resto, total = [com[0]], com[1:], 0.0
        while resto:
            x, y = self._centro(rota[-1])
            seguinte = min(resto, key=lambda c: math.dist((x, y), self._centro(c)))
            total += math.dist((x, y), self._centro(seguinte))
            rota.append(seguinte)
            resto.remove(seguinte)
        rota = self._desfazer_cruzamentos(rota)
        total = sum(math.dist(self._centro(a), self._centro(b)) for a, b in zip(rota, rota[1:]))
        return rota + sem, total / 1000

    def _desfazer_cruzamentos(self, rota: list[CartaoTalhao]) -> list[CartaoTalhao]:
        """2-opt: reverse any stretch whose reversal shortens the route, until none does (the start stays first).
        Removes the crossing legs a nearest-neighbour route leaves behind."""
        pontos = [self._centro(c) for c in rota]
        melhorou = True
        while melhorou:
            melhorou = False
            for i in range(1, len(rota) - 1):
                for j in range(i + 1, len(rota)):
                    a, b = pontos[i - 1], pontos[i]
                    c = pontos[j]
                    d = pontos[j + 1] if j + 1 < len(rota) else None
                    antes = math.dist(a, b) + (math.dist(c, d) if d else 0)
                    depois = math.dist(a, c) + (math.dist(b, d) if d else 0)
                    if depois < antes - 1e-6:
                        rota[i:j + 1] = reversed(rota[i:j + 1])
                        pontos[i:j + 1] = reversed(pontos[i:j + 1])
                        melhorou = True
        return rota

    def _mostrar_vista(self, indice: int) -> None:
        self.pilha_mapa.setCurrentIndex(indice)
        if indice == 1:
            self._atualizar_satelite()

    def _atualizar_satelite(self) -> None:
        """The visible stands on satellite imagery, coloured by state; clicking one opens it."""
        from eucanutri_app.ui.mapa import geojson_talhoes

        talhoes = [{"id_parcela": c.id_parcela, "geom": c.geom, "estado": c.categoria,
                    "nome": c.texto_nome} for c in self._visiveis]
        self.satelite.mostrar(geojson_talhoes(talhoes), self._online())

    def _escolher_categoria(self, categoria: str | None) -> None:
        self._categoria = categoria
        self._filtrar(self.procura.text())

    def _filtrar(self, texto: str) -> None:
        procura = _normalizar(texto).strip()
        regiao = self.regiao.currentText()
        for cartao in self.cartoes.values():
            cartao.setVisible((not procura or procura in cartao.texto_procura)
                              and (self._categoria is None or cartao.categoria == self._categoria)
                              and (regiao in ("", TODAS_REGIOES) or cartao.regiao == regiao))
        self._arrumar()

    def _arrumar(self) -> None:
        """Number the visible rows as controls, in worklist order, and redraw the course on the map."""
        self._conteudo.setUpdatesEnabled(False)  # no half-arranged frame while 169 rows move
        try:
            for cartao in self.cartoes.values():
                self._lista.removeWidget(cartao)
            visiveis = [c for c in self.cartoes.values() if not c.isHidden()]
            km = None
            if 1 < len(visiveis) <= MAX_PERCURSO:
                visiveis, km = self._ordem_de_visita(visiveis)
            for numero, cartao in enumerate(visiveis, start=1):
                cartao.controlo.definir(numero, cartao.aqui)
                self._lista.addWidget(cartao)
            self._lista.activate()
        finally:
            self._conteudo.setUpdatesEnabled(True)
        self.vazio.setVisible(bool(self.cartoes) and not visiveis)
        regiao = self.regiao.currentText()
        area = sum(c.area_ha for c in visiveis)
        regioes = {c.regiao for c in visiveis if c.regiao}
        lugar = regiao if regiao not in ("", TODAS_REGIOES) else (next(iter(regioes)) if len(regioes) == 1 else
                                                                 f"{len(regioes)} regiões")
        detalhe = f"{len(visiveis)} talhões · {area:.0f} ha".replace(".", ",")
        if len(visiveis) > MAX_PERCURSO:
            detalhe += " · filtre para ver a ordem de visita"
        elif km:
            detalhe += f" · {km:.0f} km em linha reta"
        self.mapa.definir(visiveis, f"Talhões · {lugar}" if visiveis else "Talhões", detalhe)
        self._visiveis = visiveis
        if self.satelite is not None and self.pilha_mapa.currentIndex() == 1:
            self._atualizar_satelite()
        quais = {None: "talhões", CARENCIA: "talhões em carência", SEM_CARENCIA: "talhões sem carências",
                 SEM_ANALISE: "talhões sem análise foliar"}[self._categoria]
        onde = f" em {regiao}" if regiao not in ("", TODAS_REGIOES) else ""
        dono = "Todos os " if self.mostra_todos else "Os seus "
        ordem = "por prioridade" if len(visiveis) > MAX_PERCURSO or len(visiveis) < 2 else "na ordem de visita"
        self.subtitulo.setText(f"Resumo operacional · {dono}{quais}{onde}, {ordem}")
