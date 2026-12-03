"""Home page: the technician's stands as a worklist (assigned, starred, or all), the one they are standing in first,
then the stands in deficiency, then healthy ones, then those never analysed."""
import math
from collections.abc import Callable

from PySide6.QtCore import QPointF, QRectF, QSize, Qt, Signal
from PySide6.QtGui import QColor, QFont, QIcon, QKeySequence, QPainter, QPainterPath, QPen, QPixmap, QShortcut
from PySide6.QtWidgets import (QButtonGroup, QComboBox, QFrame, QGridLayout, QHBoxLayout, QLabel, QLineEdit, QSizePolicy,
                               QPushButton, QScrollArea, QVBoxLayout, QWidget)

from eucanutri_app.dados.armazenamento import Armazenamento
from eucanutri_app.dominio.meus_talhoes import alternar_favorito, favoritos, talhao_onde_estou, talhoes_do_tecnico
from eucanutri_app.dominio.talhao import folha_por_talhao, geometria, resumo_talhao
from eucanutri_app.ui.tema import COR_ALERTA, COR_BEM, COR_SUAVE, TINTA_SEM_DADOS, TINTAS_CLASSE, VERDE

COLUNAS = 3  # at most
LARGURA_CARTAO = 320  # minimum card width plus grid spacing, for the column count
CLASSES = ("Muito baixa", "Baixa", "Média", "Alta", "Muito alta")
CURTO = {"Muito baixa": "M. baixa", "Baixa": "Baixa", "Média": "Média", "Alta": "Alta", "Muito alta": "M. alta"}
LEGENDA = ("Classes da última análise foliar (Fabres): Muito baixa · Baixa · Média · Alta · Muito alta.\n"
           "Em carência = Baixa ou Muito baixa.")
TODAS_REGIOES = "Todas as regiões"

# Card categories, in the order the home page lists them.
CARENCIA, SEM_CARENCIA, SEM_ANALISE = "carencia", "sem_carencia", "sem_analise"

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


def icone_estrela(marcada: bool, tamanho: int = 20) -> QIcon:
    """A drawn five-point star: filled amber when marked, a grey outline otherwise."""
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
    cor = QColor("#B8860B") if marcada else QColor("#7D877F")
    pintor.setPen(QPen(cor, 1.4, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
    pintor.setBrush(cor if marcada else Qt.NoBrush)
    pintor.drawPath(caminho)
    pintor.end()
    return QIcon(pixmap)


class Contorno(QWidget):
    """Small drawing of the stand outline (no map tiles: one per card would be too heavy)."""

    def __init__(self, geom, parent=None):
        super().__init__(parent)
        self.setFixedSize(84, 84)
        try:
            self._forma = geometria(geom) if geom else None
        except Exception:
            self._forma = None

    def paintEvent(self, _evento):
        pintor = QPainter(self)
        pintor.setRenderHint(QPainter.Antialiasing)
        pintor.setBrush(QColor("#E9EEE8"))
        pintor.setPen(Qt.NoPen)
        pintor.drawRoundedRect(self.rect(), 8, 8)
        if self._forma is None or self._forma.is_empty:
            return
        x0, y0, x1, y1 = self._forma.bounds
        escala = 68 / max(x1 - x0, y1 - y0, 1e-9)
        dx, dy = (84 - (x1 - x0) * escala) / 2, (84 - (y1 - y0) * escala) / 2
        caminho = QPainterPath()
        poligonos = getattr(self._forma, "geoms", [self._forma])
        for poligono in poligonos:
            pontos = [QPointF(dx + (x - x0) * escala, 84 - dy - (y - y0) * escala) for x, y in poligono.exterior.coords]
            caminho.addPolygon(pontos)
        pintor.setBrush(QColor(46, 107, 63, 60))
        pintor.setPen(QPen(QColor(VERDE), 1.6))
        pintor.drawPath(caminho)


class Severidade(QWidget):
    """Four fixed cells N · P · K · B: the fill grows stronger the further a class is from "Média",
    so a deficient stand reads at a glance without reading the words."""

    LARGURA, MINIMA, ALTURA, ESPACO = 56, 42, 38, 5  # cell width: preferred, smallest that still fits "M. baixa"

    def __init__(self, medicoes, parent=None):
        super().__init__(parent)
        self._celulas = [(m.nutriente, m.classe if m.valor is not None else None) for m in medicoes]
        n = max(len(self._celulas), 1)
        # Cells shrink with the card (3 columns on a 1280 px window) instead of being cut off.
        self.setMinimumWidth(n * (self.MINIMA + self.ESPACO) - self.ESPACO)
        self.setMaximumWidth(n * (self.LARGURA + self.ESPACO) - self.ESPACO)
        self.setFixedHeight(self.ALTURA)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        self.setToolTip(LEGENDA)
        self.setAttribute(Qt.WA_TranslucentBackground)

    def paintEvent(self, _evento):
        pintor = QPainter(self)
        pintor.setRenderHint(QPainter.Antialiasing)
        letra, classe_fonte = QFont(self.font()), QFont(self.font())
        letra.setBold(True)
        letra.setPointSizeF(self.font().pointSizeF() + 0.5)
        classe_fonte.setPointSizeF(max(7.0, self.font().pointSizeF() - 1.5))
        n = max(len(self._celulas), 1)
        largura = (self.width() - (n - 1) * self.ESPACO) / n
        for i, (nutriente, classe) in enumerate(self._celulas):
            fundo, texto = TINTAS_CLASSE.get(classe, TINTA_SEM_DADOS)
            caixa = QRectF(i * (largura + self.ESPACO), 0, largura, self.ALTURA)
            pintor.setPen(Qt.NoPen)
            pintor.setBrush(QColor(fundo))
            pintor.drawRoundedRect(caixa, 6, 6)
            pintor.setPen(QColor(texto))
            pintor.setFont(letra)
            pintor.drawText(caixa.adjusted(0, 2, 0, -caixa.height() / 2), Qt.AlignCenter, nutriente)
            pintor.setFont(classe_fonte)
            pintor.drawText(caixa.adjusted(0, caixa.height() / 2 - 2, 0, -2), Qt.AlignCenter,
                            CURTO.get(classe, "sem dados"))


class CartaoTalhao(QFrame):
    aberto = Signal(str)

    def __init__(self, armazenamento: Armazenamento, parcela: dict, marcado: bool, atribuido: bool, aqui: bool = False,
                 folha: tuple | None = None):
        super().__init__(objectName="cartao")
        self._arm = armazenamento
        self.id_parcela = parcela["id_parcela"]
        self.regiao = str(parcela.get("regiao") or "")
        self.texto_procura = " ".join(_normalizar(parcela.get(c)) for c in ("dcr_ext_14", "cod_talhao", "regiao"))
        self.setCursor(Qt.PointingHandCursor)
        self.setFocusPolicy(Qt.StrongFocus)  # Tab reaches the card; Enter or Space opens it
        self.setMinimumWidth(300)
        if folha is None:
            resumo = resumo_talhao(armazenamento, self.id_parcela)
            folha = (resumo.folha, resumo.carencias_folha)
        medicoes, carencias = folha
        self.n_carencias = len(carencias or [])

        # The stand code is the title; the property name, in normal case, sits above it as a label.
        propriedade = QLabel(nome_propriedade(parcela.get("dcr_ext_14")) or self.id_parcela)
        propriedade.setProperty("class", "suave")
        propriedade.setWordWrap(True)
        titulo = QLabel(str(parcela.get("cod_talhao") or self.id_parcela))
        titulo.setProperty("class", "tituloCartao")
        etiquetas = [self.regiao]
        if parcela.get("area_ha"):
            etiquetas.append(f"{parcela['area_ha']:.1f} ha")
        if atribuido:
            etiquetas.append("atribuído")
        subtitulo = QLabel(" · ".join(e for e in etiquetas if e))
        subtitulo.setProperty("class", "suave")

        self.botao_estrela = QPushButton()
        self.botao_estrela.setFlat(True)
        self.botao_estrela.setFixedSize(32, 32)
        self.botao_estrela.setIconSize(QSize(20, 20))
        self.botao_estrela.setStyleSheet("border: none; background: transparent;")
        self.botao_estrela.clicked.connect(self._alternar)
        self._mostrar_estrela(marcado)

        analisado = any(m.valor is not None for m in medicoes)
        if analisado:
            linhas = [f"{m.nutriente} {m.classe or 'sem dados'}" for m in medicoes]
            if carencias:
                self.categoria = CARENCIA
                estado = f"<b style='color:{COR_ALERTA}'>Em carência: {', '.join(carencias)}</b>"
            else:
                self.categoria = SEM_CARENCIA
                estado = f"<span style='color:{COR_BEM}'>Sem carências na última análise</span>"
        else:
            linhas = []
            self.categoria = SEM_ANALISE
            estado = f"<span style='color:{COR_SUAVE}'>Sem análise foliar</span>"
        self._resumo = " · ".join(linhas)  # plain-text version of the cells, for texto()
        self._estado = QLabel(estado)
        self._estado.setTextFormat(Qt.RichText)
        self._estado.setWordWrap(True)
        self._estado.setStyleSheet("background: transparent;")

        self._aqui = QLabel("● Está aqui" if aqui else "")
        self._aqui.setStyleSheet(f"color: {VERDE}; font-weight: 600; background: transparent;")
        self._aqui.setVisible(aqui)

        textos = QVBoxLayout()
        textos.setSpacing(2)
        cabecalho = QHBoxLayout()
        nomes = QVBoxLayout()
        nomes.setSpacing(0)
        nomes.addWidget(propriedade)
        nomes.addWidget(titulo)
        cabecalho.addLayout(nomes, 1)
        cabecalho.addWidget(self.botao_estrela, 0, Qt.AlignTop)
        textos.addLayout(cabecalho)
        textos.addWidget(subtitulo)
        textos.addWidget(self._aqui)
        textos.addSpacing(6)
        if analisado:
            textos.addWidget(Severidade(medicoes))
            textos.addSpacing(2)
        textos.addWidget(self._estado)
        textos.addStretch(1)
        corpo = QHBoxLayout(self)
        corpo.setContentsMargins(14, 12, 10, 12)
        corpo.setSpacing(12)
        corpo.addWidget(Contorno(parcela.get("geom")), 0, Qt.AlignTop)
        corpo.addLayout(textos, 1)
        if aqui:
            self.setStyleSheet(f"QFrame#cartao {{ border: 2px solid {VERDE}; }}")

    def _mostrar_estrela(self, marcado: bool) -> None:
        self.botao_estrela.setIcon(icone_estrela(marcado))
        self.botao_estrela.setToolTip("Tirar dos meus talhões" if marcado else "Marcar como meu talhão")
        self.botao_estrela.setAccessibleName(self.botao_estrela.toolTip())

    def _alternar(self) -> None:
        self._mostrar_estrela(alternar_favorito(self._arm, self.id_parcela))

    def texto(self) -> str:
        from PySide6.QtGui import QTextDocument

        documento = QTextDocument()
        documento.setHtml(self._aqui.text() + "<br>" + self._estado.text())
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
            fechar = QPushButton("✕", objectName="fecharAviso")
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
            + "&nbsp;&nbsp; <span style='color:#5F6B64'>Em carência = Baixa ou Muito baixa.</span>")


class EcraInicio(QWidget):
    def __init__(self, armazenamento: Armazenamento, ao_abrir: Callable[[str], None]):
        super().__init__()
        self._arm, self._ao_abrir = armazenamento, ao_abrir
        self._posicao: tuple[float, float] | None = None
        self.cartoes: dict[str, CartaoTalhao] = {}  # in worklist order
        self.destaque: CartaoTalhao | None = None
        self.mostra_todos = False  # True when nothing is assigned or starred, so every stand shows
        self._categoria: str | None = None  # None = all
        self._colunas = COLUNAS

        titulo = QLabel("Os meus talhões")
        titulo.setStyleSheet("font-size: 18pt; font-weight: 600;")
        self.aviso_todos = _Aviso(armazenamento, META_AVISO_TODOS_FECHADO,
                                  "Ainda não tem talhões atribuídos, por isso aparecem todos. "
                                  "Marque os seus com a estrela para ver só esses.")
        self.legenda = _Aviso(armazenamento, META_LEGENDA_FECHADA, _legenda_html())
        self.aviso_local = _Aviso(armazenamento, None,
                                  "Localização indisponível: o talhão onde está não é destacado. "
                                  "Ative a localização do Windows para o ver primeiro.")
        self.aviso_local.hide()

        self.procura = QLineEdit(placeholderText="Procurar propriedade, talhão ou região (Ctrl+F)")
        self.procura.setClearButtonEnabled(True)
        self.procura.setMaximumWidth(420)
        self.procura.textChanged.connect(self._filtrar)
        QShortcut(QKeySequence.Find, self, activated=lambda: (self.procura.setFocus(), self.procura.selectAll()))
        self.regiao = QComboBox()
        self.regiao.setMinimumWidth(170)
        self.regiao.setAccessibleName("Região")
        self.regiao.currentTextChanged.connect(lambda _: self._filtrar(self.procura.text()))
        linha_procura = QHBoxLayout()
        linha_procura.setSpacing(8)
        linha_procura.addWidget(self.procura, 1)
        linha_procura.addWidget(self.regiao)
        linha_procura.addStretch(1)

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

        self._grelha = QGridLayout()
        self._grelha.setSpacing(12)
        self._grelha.setAlignment(Qt.AlignTop)
        self._conteudo = conteudo = QWidget()
        conteudo.setObjectName("conteudoInicio")
        conteudo.setStyleSheet("QWidget#conteudoInicio { background: transparent; }")
        conteudo.setLayout(self._grelha)
        self._rolar = _Rolagem()
        self._rolar.setWidgetResizable(True)
        self._rolar.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self._rolar.setWidget(conteudo)
        self._rolar.largura.connect(self._largura_mudou)  # recount columns whenever the visible width changes

        self.vazio = QLabel("Nenhum talhão corresponde à procura. Apague o texto ou escolha «Todos».")
        self.vazio.setProperty("class", "suave")
        self.vazio.setAlignment(Qt.AlignHCenter | Qt.AlignTop)
        self.vazio.hide()

        disposicao = QVBoxLayout(self)
        disposicao.setContentsMargins(20, 16, 20, 16)
        disposicao.setSpacing(8)
        disposicao.addWidget(titulo)
        for aviso in (self.aviso_todos, self.aviso_local, self.legenda):
            disposicao.addWidget(aviso)
        disposicao.addSpacing(4)
        disposicao.addLayout(linha_procura)
        disposicao.addLayout(barra_filtros)
        disposicao.addSpacing(4)
        disposicao.addWidget(self.vazio)
        disposicao.addWidget(self._rolar, 1)
        self.legenda.setVisible(not self.legenda.fechado())
        self.atualizar()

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
            self._grelha.removeWidget(cartao)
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
        rotulos = {None: f"Todos · {len(self.cartoes)}", CARENCIA: f"Em carência · {contagem[CARENCIA]}",
                   SEM_CARENCIA: f"Sem carências · {contagem[SEM_CARENCIA]}",
                   SEM_ANALISE: f"Sem análise · {contagem[SEM_ANALISE]}"}
        for categoria, botao in self.filtros.items():
            botao.setText(rotulos[categoria])
            botao.setVisible(categoria is None or contagem[categoria] > 0)
        if self._categoria is not None and not contagem[self._categoria]:
            self._categoria = None
            self.filtros[None].setChecked(True)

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
        """Place the visible cards in reading order with as many columns as fit, so hidden cards leave no holes."""
        self._conteudo.setUpdatesEnabled(False)  # no half-arranged frame while 169 cards move
        try:
            for cartao in self.cartoes.values():
                self._grelha.removeWidget(cartao)
            visiveis = [c for c in self.cartoes.values() if not c.isHidden()]
            for i, cartao in enumerate(visiveis):
                self._grelha.addWidget(cartao, i // self._colunas, i % self._colunas)
            for coluna in range(COLUNAS):
                self._grelha.setColumnStretch(coluna, 1 if coluna < self._colunas else 0)
            self._grelha.activate()
        finally:
            self._conteudo.setUpdatesEnabled(True)
        self.vazio.setVisible(bool(self.cartoes) and not visiveis)

    def _largura_mudou(self, largura: int) -> None:
        colunas = max(1, min(COLUNAS, (largura + 12) // LARGURA_CARTAO))
        if colunas != self._colunas:
            self._colunas = colunas
            self._arrumar()


class _Rolagem(QScrollArea):
    """Scroll area that reports its visible width, so the grid can choose how many columns fit."""

    largura = Signal(int)

    def resizeEvent(self, evento):
        super().resizeEvent(evento)
        self.largura.emit(self.viewport().width())
