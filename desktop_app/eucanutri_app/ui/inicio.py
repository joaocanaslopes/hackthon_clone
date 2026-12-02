"""Home page: the technician's stands as cards (assigned, starred, or all), the one they are standing in first."""
from collections.abc import Callable

from PySide6.QtCore import QPointF, Qt, Signal
from PySide6.QtGui import QColor, QPainter, QPainterPath, QPen
from PySide6.QtWidgets import (QFrame, QGridLayout, QHBoxLayout, QLabel, QLineEdit, QPushButton, QScrollArea,
                               QVBoxLayout, QWidget)

from eucanutri_app.dados.armazenamento import Armazenamento
from eucanutri_app.dominio.meus_talhoes import alternar_favorito, favoritos, talhao_onde_estou, talhoes_do_tecnico
from eucanutri_app.dominio.talhao import folha_por_talhao, geometria, resumo_talhao
from eucanutri_app.ui.cartoes import chip_classe
from eucanutri_app.ui.tema import VERDE

COLUNAS = 3


def _normalizar(texto) -> str:
    import unicodedata

    texto = unicodedata.normalize("NFKD", str(texto or ""))
    return "".join(c for c in texto if not unicodedata.combining(c)).lower()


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


class CartaoTalhao(QFrame):
    aberto = Signal(str)

    def __init__(self, armazenamento: Armazenamento, parcela: dict, marcado: bool, atribuido: bool, aqui: bool = False,
                 folha: tuple | None = None):
        super().__init__(objectName="cartao")
        self._arm = armazenamento
        self.id_parcela = parcela["id_parcela"]
        self.texto_procura = " ".join(_normalizar(parcela.get(c)) for c in ("dcr_ext_14", "cod_talhao", "regiao"))
        self.setCursor(Qt.PointingHandCursor)
        self.setMinimumWidth(300)
        if folha is None:
            resumo = resumo_talhao(armazenamento, self.id_parcela)
            folha = (resumo.folha, resumo.carencias_folha)
        medicoes, carencias = folha

        titulo = QLabel(f"{parcela.get('dcr_ext_14') or self.id_parcela} · {parcela.get('cod_talhao') or ''}")
        titulo.setProperty("class", "tituloCartao")
        titulo.setWordWrap(True)
        etiquetas = [str(parcela.get("regiao") or "")]
        if parcela.get("area_ha"):
            etiquetas.append(f"{parcela['area_ha']:.1f} ha")
        if atribuido:
            etiquetas.append("atribuído")
        subtitulo = QLabel(" · ".join(e for e in etiquetas if e))
        subtitulo.setProperty("class", "suave")

        self.botao_estrela = QPushButton()
        self.botao_estrela.setFlat(True)
        self.botao_estrela.setFixedWidth(36)
        self.botao_estrela.setToolTip("Marcar como meu talhão")
        self.botao_estrela.clicked.connect(self._alternar)
        self._mostrar_estrela(marcado)

        if any(m.valor is not None for m in medicoes):
            linhas = [f"<b>{m.nutriente}</b> {chip_classe(m.classe)}" for m in medicoes]
            estado = "&nbsp;&nbsp;".join(linhas)
            if carencias:
                estado += f"<br><b style='color:#C0392B'>Em carência: {', '.join(carencias)}</b>"
            else:
                estado += "<br><span style='color:#27AE60'>Sem carências na última análise</span>"
        else:
            estado = "<span style='color:#6B7770'>Sem análise foliar</span>"
        self._estado = QLabel(estado)
        self._estado.setTextFormat(Qt.RichText)
        self._estado.setWordWrap(True)
        self._estado.setStyleSheet("background: transparent;")

        self._aqui = QLabel("📍 Está aqui" if aqui else "")
        self._aqui.setStyleSheet(f"color: {VERDE}; font-weight: 600; background: transparent;")
        self._aqui.setVisible(aqui)

        textos = QVBoxLayout()
        cabecalho = QHBoxLayout()
        cabecalho.addWidget(titulo, 1)
        cabecalho.addWidget(self.botao_estrela, 0, Qt.AlignTop)
        textos.addLayout(cabecalho)
        textos.addWidget(subtitulo)
        textos.addWidget(self._aqui)
        textos.addWidget(self._estado)
        textos.addStretch(1)
        corpo = QHBoxLayout(self)
        corpo.setContentsMargins(14, 12, 10, 12)
        corpo.addWidget(Contorno(parcela.get("geom")), 0, Qt.AlignTop)
        corpo.addLayout(textos, 1)
        if aqui:
            self.setStyleSheet(f"QFrame#cartao {{ border: 2px solid {VERDE}; }}")

    def _mostrar_estrela(self, marcado: bool) -> None:
        self.botao_estrela.setText("★" if marcado else "☆")
        self.botao_estrela.setStyleSheet(f"font-size: 16pt; border: none; color: {'#E6A817' if marcado else '#9AA59E'};")

    def _alternar(self) -> None:
        self._mostrar_estrela(alternar_favorito(self._arm, self.id_parcela))

    def texto(self) -> str:
        from PySide6.QtGui import QTextDocument

        documento = QTextDocument()
        documento.setHtml(self._aqui.text() + "<br>" + self._estado.text())
        return documento.toPlainText()

    def mouseReleaseEvent(self, evento):
        if evento.button() == Qt.LeftButton:
            self.aberto.emit(self.id_parcela)
        super().mouseReleaseEvent(evento)


class EcraInicio(QWidget):
    def __init__(self, armazenamento: Armazenamento, ao_abrir: Callable[[str], None]):
        super().__init__()
        self._arm, self._ao_abrir = armazenamento, ao_abrir
        self._posicao: tuple[float, float] | None = None
        self.cartoes: dict[str, CartaoTalhao] = {}
        self.destaque: CartaoTalhao | None = None

        titulo = QLabel("Os meus talhões")
        titulo.setStyleSheet("font-size: 18pt; font-weight: 600;")
        self.aviso_todos = QLabel("Ainda não tem talhões atribuídos nem marcados com ☆, por isso aparecem todos.")
        self.aviso_todos.setProperty("class", "suave")
        self.procura = QLineEdit(placeholderText="Procurar propriedade, talhão ou região")
        self.procura.setMaximumWidth(420)
        self.procura.textChanged.connect(self._filtrar)

        self._grelha = QGridLayout()
        self._grelha.setSpacing(12)
        self._grelha.setAlignment(Qt.AlignTop)
        for coluna in range(COLUNAS):
            self._grelha.setColumnStretch(coluna, 1)
        conteudo = QWidget()
        conteudo.setObjectName("conteudoInicio")
        conteudo.setStyleSheet("QWidget#conteudoInicio { background: transparent; }")
        conteudo.setLayout(self._grelha)
        rolar = QScrollArea()
        rolar.setWidgetResizable(True)
        rolar.setWidget(conteudo)

        disposicao = QVBoxLayout(self)
        disposicao.setContentsMargins(20, 16, 20, 16)
        disposicao.addWidget(titulo)
        disposicao.addWidget(self.aviso_todos)
        disposicao.addWidget(self.procura)
        disposicao.addWidget(rolar, 1)
        self.atualizar()

    def definir_posicao(self, lat: float, lon: float) -> None:
        self._posicao = (lat, lon)
        self.atualizar()

    def atualizar(self) -> None:
        while self._grelha.count():
            self._grelha.takeAt(0).widget().deleteLater()
        self.cartoes.clear()
        self.destaque = None
        inicio = talhoes_do_tecnico(self._arm)
        self.aviso_todos.setVisible(inicio.todos)
        aqui = talhao_onde_estou(self._arm, *self._posicao) if self._posicao else None
        talhoes = inicio.talhoes
        if aqui:  # the stand the technician is standing in goes first, even if it is not one of theirs
            talhoes = [aqui] + [p for p in talhoes if p["id_parcela"] != aqui["id_parcela"]]
        marcados = favoritos(self._arm)
        folhas = folha_por_talhao(self._arm)
        for i, parcela in enumerate(talhoes):
            cartao = CartaoTalhao(self._arm, parcela, parcela["id_parcela"] in marcados,
                                  parcela["id_parcela"] in inicio.atribuidos,
                                  aqui is not None and parcela["id_parcela"] == aqui["id_parcela"],
                                  folhas.get(parcela["id_parcela"]))
            cartao.aberto.connect(self._ao_abrir)
            self._grelha.addWidget(cartao, i // COLUNAS, i % COLUNAS)
            self.cartoes[parcela["id_parcela"]] = cartao
            if i == 0 and aqui:
                self.destaque = cartao
        self._filtrar(self.procura.text())

    def _filtrar(self, texto: str) -> None:
        procura = _normalizar(texto).strip()
        for cartao in self.cartoes.values():
            cartao.setVisible(not procura or procura in cartao.texto_procura)
