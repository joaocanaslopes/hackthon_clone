"""One stand, laid out as the team's Figma Make design: a hero (back link, code chip, name, facts and actions), the
priority callout, then the stand outline beside its recent context and visual history, and the lab results as
five-step scale rows."""
from collections.abc import Callable
from math import cos, radians

from PySide6.QtCore import QPointF, QRectF, Qt, Signal
from PySide6.QtGui import QColor, QFont, QPainter, QPainterPath, QPen
from PySide6.QtWidgets import (QFrame, QHBoxLayout, QLabel, QPushButton, QScrollArea, QStackedWidget, QVBoxLayout,
                               QWidget)

from eucanutri_app.dados.armazenamento import Armazenamento
from eucanutri_app.dominio.meus_talhoes import alternar_favorito, favoritos
from eucanutri_app.dominio.talhao import ResumoTalhao, resumo_talhao
from eucanutri_app.ui.cartoes import (CartaoResultados, cabeca_cartao, etiqueta, item_cronologia, linha_contexto,
                                      valor_medicao)
from eucanutri_app.ui.icones import estrela_cheia, icone, pixmap
from eucanutri_app.ui.inicio import FUNDO_MAPA, icone_estrela, nome_propriedade
from eucanutri_app.ui.mapa import geojson_talhao
from eucanutri_app.ui.tema import AMBAR, COR_SUAVE, VERDE

REGIME = {2: "1.ª rotação", 3: "Talhadia"}
AZUL = "#2778B8"
MESES = ("jan.", "fev.", "mar.", "abr.", "mai.", "jun.", "jul.", "ago.", "set.", "out.", "nov.", "dez.")


def rotulo_talhao(p: dict) -> str:
    return " · ".join(str(x) for x in (nome_propriedade(p.get("dcr_ext_14")), p.get("cod_talhao"), p.get("regiao")) if x)


def _data_curta(valor) -> str:
    texto = str(valor or "")[:10]
    if len(texto) == 10 and texto[4] == "-":
        return f"{int(texto[8:10])} {MESES[int(texto[5:7]) - 1]} {texto[:4]}"
    return texto or "sem data"


def _numero(texto: float) -> str:
    return f"{texto:g}".replace(".", ",")


class MapaContorno(QWidget):
    """The stand outline drawn on the khaki base of the design, with the georeferenced photos as pins and a label box
    in the corner. Works offline; the satellite view is the optional Leaflet map."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumHeight(330)
        self._aneis: list[list[tuple[float, float]]] = []
        self._fotos: list[tuple[float, float]] = []
        self._rotulo = ("", "")

    def mostrar(self, geojson: dict, codigo: str, nome: str) -> None:
        self._aneis, self._fotos = [], []
        for elemento in geojson.get("features", []):
            g = elemento["geometry"]
            if g["type"] == "Polygon":
                self._aneis.append([tuple(c) for c in g["coordinates"][0]])
            elif g["type"] == "MultiPolygon":
                self._aneis.extend([tuple(c) for c in poligono[0]] for poligono in g["coordinates"])
            elif g["type"] == "Point":
                self._fotos.append(tuple(g["coordinates"]))
        self._rotulo = (codigo, nome)
        self.update()

    def _projecao(self, caixa: QRectF):
        pontos = [p for anel in self._aneis for p in anel] or self._fotos
        if not pontos:
            return None
        lat0 = sum(p[1] for p in pontos) / len(pontos)
        fator = cos(radians(lat0))
        xs, ys = [p[0] * fator for p in pontos], [p[1] for p in pontos]
        largura, altura = max(max(xs) - min(xs), 1e-6), max(max(ys) - min(ys), 1e-6)
        escala = min(caixa.width() / largura, caixa.height() / altura)
        cx, cy = (max(xs) + min(xs)) / 2, (max(ys) + min(ys)) / 2
        return lambda lon, lat: QPointF(caixa.center().x() + (lon * fator - cx) * escala,
                                        caixa.center().y() - (lat - cy) * escala)

    def paintEvent(self, _evento):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        fora = QRectF(self.rect()).adjusted(0.5, 0.5, -0.5, -0.5)
        recorte = QPainterPath()
        recorte.addRoundedRect(fora, 6, 6)
        p.setClipPath(recorte)
        p.fillRect(fora, QColor(FUNDO_MAPA))
        p.setPen(QPen(QColor(255, 255, 255, 40), 6))
        passo = 26
        for i in range(-int(self.height()), int(self.width()) + int(self.height()), passo):
            p.drawLine(i, 0, i - self.height(), self.height())
        projecao = self._projecao(fora.adjusted(70, 60, -70, -60))
        if projecao is None:
            p.setPen(QColor("#4F4B36"))
            p.drawText(fora, Qt.AlignCenter, "Sem geometria do talhão")
        else:
            for anel in self._aneis:
                caminho = QPainterPath()
                caminho.moveTo(projecao(*anel[0]))
                for ponto in anel[1:]:
                    caminho.lineTo(projecao(*ponto))
                caminho.closeSubpath()
                p.setBrush(QColor(46, 158, 87, 150))
                p.setPen(QPen(QColor("#FFFFFF"), 2.5))
                p.drawPath(caminho)
            for lon, lat in self._fotos:
                centro = projecao(lon, lat)
                p.setPen(QPen(QColor("#FFFFFF"), 2))
                p.setBrush(QColor(AZUL))
                p.drawEllipse(centro, 6, 6)
        p.setClipping(False)
        codigo, nome = self._rotulo
        if codigo or nome:
            caixa = QRectF(14, 14, 190, 46)
            p.setPen(Qt.NoPen)
            p.setBrush(QColor(255, 255, 255, 235))
            p.drawRoundedRect(caixa, 6, 6)
            letra = QFont(self.font())
            letra.setPointSizeF(9)
            letra.setBold(True)
            p.setFont(letra)
            p.setPen(QColor("#17231D"))
            p.drawText(caixa.adjusted(10, 6, -8, -24), Qt.AlignLeft | Qt.AlignVCenter, codigo)
            letra.setBold(False)
            letra.setPointSizeF(8)
            p.setFont(letra)
            p.setPen(QColor(COR_SUAVE))
            p.drawText(caixa.adjusted(10, 24, -8, -6), Qt.AlignLeft | Qt.AlignVCenter, nome)
        if self._fotos:
            letra = QFont(self.font())
            letra.setPointSizeF(8)
            p.setFont(letra)
            legenda = QRectF(14, self.height() - 38, 196, 24)
            p.setPen(Qt.NoPen)
            p.setBrush(QColor(255, 255, 255, 235))
            p.drawRoundedRect(legenda, 5, 5)
            p.setBrush(QColor(AZUL))
            p.drawEllipse(QPointF(legenda.left() + 14, legenda.center().y()), 4.5, 4.5)
            p.setPen(QColor("#17231D"))
            p.drawText(legenda.adjusted(26, 0, 0, 0), Qt.AlignLeft | Qt.AlignVCenter, "Fotografia georreferenciada")


class EcraTalhao(QWidget):
    barra_mudou = Signal()

    def __init__(self, armazenamento: Armazenamento, ao_nova_visita: Callable[[str], None],
                 ao_analisar_foto: Callable[[str], None], ao_voltar: Callable[[], None],
                 com_mapa: bool = True, online: Callable[[], bool] = lambda: True):
        super().__init__()
        self._arm, self._online = armazenamento, online
        self._atual: str | None = None
        self.titulo_pagina, self.antetitulo = "Talhão", ""

        # --- hero ---
        self.botao_voltar = QPushButton("←  Voltar aos talhões")
        self.botao_voltar.setProperty("class", "ligacao")
        self.botao_voltar.setCursor(Qt.PointingHandCursor)
        self.botao_voltar.clicked.connect(ao_voltar)
        self.codigo = QLabel()
        self.codigo.setStyleSheet("background: #E1EEE7; color: #1C7840; border-radius: 4px; padding: 3px 8px;"
                                  " font-weight: 700; font-size: 8.5pt;")
        self.titulo = QLabel()
        self.titulo.setStyleSheet("font-size: 19pt; font-weight: 700; color: #17231D;")
        self.subtitulo = QLabel()
        self.subtitulo.setProperty("class", "suave")
        self.botao_estrela = QPushButton()
        self.botao_estrela.setProperty("class", "secundario")
        self.botao_estrela.clicked.connect(self._alternar)
        self.botao_foto = QPushButton("Analisar foto")
        self.botao_foto.setProperty("class", "secundario")
        self.botao_foto.setIcon(icone("camara", AZUL))
        self.botao_foto.clicked.connect(lambda: self._atual and ao_analisar_foto(self._atual))
        self.botao_nova_visita = QPushButton("+  Nova visita")
        self.botao_nova_visita.setProperty("class", "primario")
        self.botao_nova_visita.clicked.connect(lambda: self._atual and ao_nova_visita(self._atual))
        linha_titulo = QHBoxLayout()
        linha_titulo.setSpacing(10)
        linha_titulo.addWidget(self.codigo, 0, Qt.AlignVCenter)
        linha_titulo.addWidget(self.titulo, 1)
        textos = QVBoxLayout()
        textos.setSpacing(4)
        textos.addWidget(self.botao_voltar, 0, Qt.AlignLeft)
        textos.addLayout(linha_titulo)
        textos.addWidget(self.subtitulo)
        heroi = QHBoxLayout()
        heroi.setSpacing(8)
        heroi.addLayout(textos, 1)
        for botao in (self.botao_estrela, self.botao_foto, self.botao_nova_visita):
            heroi.addWidget(botao, 0, Qt.AlignBottom)

        # --- priority callout ---
        self.alerta = QFrame(objectName="alerta")
        self.texto_alerta = QLabel()
        self.texto_alerta.setTextFormat(Qt.RichText)
        self.texto_alerta.setWordWrap(True)
        icone_alerta = QLabel()
        icone_alerta.setPixmap(pixmap("alerta", AMBAR, 20))
        linha_alerta = QHBoxLayout(self.alerta)
        linha_alerta.setContentsMargins(14, 12, 14, 12)
        linha_alerta.setSpacing(12)
        linha_alerta.addWidget(icone_alerta, 0, Qt.AlignTop)
        linha_alerta.addWidget(self.texto_alerta, 1)
        linha_alerta.addWidget(etiqueta("Prioridade alta", "aviso"), 0, Qt.AlignVCenter)
        self.alerta.hide()

        # --- map card ---
        self.contorno = MapaContorno()
        self.mapa = None
        self.pilha_mapa = QStackedWidget()
        self.pilha_mapa.addWidget(self.contorno)
        self.botao_satelite = QPushButton("Ver satélite")
        self.botao_satelite.setProperty("class", "ligacao")
        self.botao_satelite.setCursor(Qt.PointingHandCursor)
        self.botao_satelite.setVisible(com_mapa)
        if com_mapa:
            from eucanutri_app.ui.mapa import MapaTalhao

            self.mapa = MapaTalhao()
            self.pilha_mapa.addWidget(self.mapa)
            self.botao_satelite.clicked.connect(self._alternar_mapa)
        self.pe_fotos = QLabel()
        self.pe_fotos.setProperty("class", "pequeno")
        self.pe_data = QLabel()
        self.pe_data.setProperty("class", "pequeno")
        pe = QHBoxLayout()
        pe.addWidget(self.pe_fotos, 1)
        pe.addWidget(self.pe_data)
        cartao_mapa = QFrame(objectName="secao")
        coluna_mapa = QVBoxLayout(cartao_mapa)
        coluna_mapa.setContentsMargins(18, 16, 18, 14)
        coluna_mapa.setSpacing(12)
        coluna_mapa.addLayout(cabeca_cartao("Localização e registos", "Limite do talhão", self.botao_satelite))
        coluna_mapa.addWidget(self.pilha_mapa, 1)
        coluna_mapa.addLayout(pe)

        # --- context and history ---
        self.cartao_contexto = QFrame(objectName="secao")
        self._linhas_contexto = QVBoxLayout()
        self._linhas_contexto.setSpacing(0)
        coluna_contexto = QVBoxLayout(self.cartao_contexto)
        coluna_contexto.setContentsMargins(18, 16, 18, 10)
        coluna_contexto.setSpacing(8)
        coluna_contexto.addLayout(cabeca_cartao("Fatores externos", "Contexto recente"))
        coluna_contexto.addLayout(self._linhas_contexto)
        self.cartao_historico = QFrame(objectName="secao")
        self._linhas_historico = QVBoxLayout()
        self._linhas_historico.setSpacing(0)
        coluna_historico = QVBoxLayout(self.cartao_historico)
        coluna_historico.setContentsMargins(18, 16, 18, 12)
        coluna_historico.setSpacing(12)
        coluna_historico.addLayout(cabeca_cartao("Registos anteriores", "Histórico visual"))
        coluna_historico.addLayout(self._linhas_historico)
        coluna_historico.addStretch(1)
        direita = QVBoxLayout()
        direita.setSpacing(14)
        direita.addWidget(self.cartao_contexto)
        direita.addWidget(self.cartao_historico, 1)
        grelha = QHBoxLayout()
        grelha.setSpacing(14)
        grelha.addWidget(cartao_mapa, 145)
        grelha.addLayout(direita, 75)

        # --- lab results ---
        self.cartao_folha = CartaoResultados("Análise foliar", "Colheita")
        self.cartao_solo = CartaoResultados("Análise de solo", "Colheita")
        resultados = QHBoxLayout()
        resultados.setSpacing(14)
        resultados.addWidget(self.cartao_folha, 1)
        resultados.addWidget(self.cartao_solo, 1)

        pagina = QWidget(objectName="transparente")
        conteudo = QVBoxLayout(pagina)
        conteudo.setContentsMargins(28, 22, 28, 24)
        conteudo.setSpacing(16)
        conteudo.addLayout(heroi)
        conteudo.addWidget(self.alerta)
        conteudo.addLayout(grelha)
        conteudo.addLayout(resultados)
        conteudo.addStretch(1)
        rolar = QScrollArea()
        rolar.setWidgetResizable(True)
        rolar.setFrameShape(QFrame.NoFrame)
        rolar.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        rolar.setWidget(pagina)
        rolar.viewport().setObjectName("transparente")
        disposicao = QVBoxLayout(self)
        disposicao.setContentsMargins(0, 0, 0, 0)
        disposicao.addWidget(rolar)

    # ------------------------------------------------------------------------------------------------------------------
    def abrir(self, id_parcela: str) -> None:
        self._atual = id_parcela
        resumo = resumo_talhao(self._arm, id_parcela)
        p = resumo.parcela
        propriedade = nome_propriedade(p.get("dcr_ext_14"))
        codigo = str(p.get("cod_talhao") or id_parcela)
        self.codigo.setText(codigo)
        self.titulo.setText(propriedade or codigo)
        detalhes = [p.get("regiao"), f"{p['area_ha']:.1f} ha".replace(".", ",") if p.get("area_ha") else "",
                    f"Clone {p['clone']}" if p.get("clone") else "",
                    f"{_numero(p['idade'])} anos" if p.get("idade") else "", REGIME.get(p.get("cd_regime"), "")]
        self.subtitulo.setText(" · ".join(str(d) for d in detalhes if d))
        self.titulo_pagina = propriedade or codigo
        self.antetitulo = f"Talhão {codigo}"
        self._mostrar_estrela(id_parcela in favoritos(self._arm))
        self._preencher(resumo)
        geojson = geojson_talhao(p, resumo.fotos)
        area = (" · " + f"{p['area_ha']:.1f} ha".replace(".", ",")) if p.get("area_ha") else ""
        self.contorno.mostrar(geojson, codigo, f"{propriedade}{area}")
        if self.mapa is not None:
            self.mapa.mostrar(geojson, self._online())
        self.barra_mudou.emit()

    def _alternar_mapa(self) -> None:
        satelite = self.pilha_mapa.currentIndex() == 0
        self.pilha_mapa.setCurrentIndex(1 if satelite else 0)
        self.botao_satelite.setText("Ver contorno" if satelite else "Ver satélite")

    def _mostrar_estrela(self, marcado: bool) -> None:
        self.botao_estrela.setText("Meu talhão" if marcado else "Marcar como meu")
        self.botao_estrela.setIcon(estrela_cheia(VERDE) if marcado else icone_estrela(False))

    def _alternar(self) -> None:
        if self._atual:
            self._mostrar_estrela(alternar_favorito(self._arm, self._atual))

    @staticmethod
    def _limpar(disposicao: QVBoxLayout) -> None:
        while disposicao.count():
            item = disposicao.takeAt(0)
            widget = item.widget()
            if widget is not None:
                widget.hide()
                widget.deleteLater()

    def _preencher(self, r: ResumoTalhao) -> None:
        if r.carencias_folha:
            nutrientes = " + ".join(r.carencias_folha)
            self.texto_alerta.setText(f"<b style='font-size:10.5pt'>Indícios de carência de {nutrientes}</b><br>"
                                      "Hipótese baseada na última análise foliar e no contexto disponível. "
                                      "Requer confirmação no terreno.")
            self.alerta.show()
        else:
            self.alerta.hide()
        self.cartao_folha.definir(r.folha)
        self.cartao_solo.definir(r.solo)
        self._preencher_contexto(r)
        self._preencher_historico(r)
        n = len(r.fotos)
        self.pe_fotos.setText(f"{n} fotografias georreferenciadas" if n != 1 else "1 fotografia georreferenciada")
        data = next((m.data for m in r.folha if m.data), None)
        self.pe_data.setText(f"Última análise: {_data_curta(data)}" if data else "Sem análise foliar")

    def _preencher_contexto(self, r: ResumoTalhao) -> None:
        self._limpar(self._linhas_contexto)
        estilos = {"seca": ("sol", "#FFF1DD", "#C77D24"), "geada": ("floco", "#E7F1FA", AZUL)}
        linhas = []
        for c in r.contexto or []:
            estado = str(c.get("estado") or "")
            nome = str(c.get("condicao") or c.get("codigo") or "")
            forma, fundo, cor = estilos.get(nome.lower(), ("atividade", "#EEF2F0", "#596A62"))
            if estado in ("provavel", "presente"):
                badge = etiqueta("A considerar", "aviso")
            elif estado in ("improvavel", "ausente"):
                badge = etiqueta("Sem sinal", "bem")
            else:
                badge = etiqueta("Dados insuficientes")
            linhas.append(linha_contexto(forma, fundo, cor, nome.capitalize(), estado.replace("_", " ").capitalize(), badge))
        if not r.contexto:
            for nome, forma, fundo, cor in (("Seca", "sol", "#FFF1DD", "#C77D24"), ("Geada", "floco", "#E7F1FA", AZUL)):
                linhas.append(linha_contexto(forma, fundo, cor, nome, "Sem dados meteorológicos locais",
                                             etiqueta("Dados insuficientes")))
        ph = next((m for m in r.solo if m.nutriente == "pH" and m.valor is not None), None)
        if ph is not None:
            acido = ph.valor < 5.5
            linhas.append(linha_contexto("", "#F7EDE6", "#A34D32", "Acidez do solo", f"pH {valor_medicao(ph)}",
                                         etiqueta("A considerar" if acido else "Dentro do intervalo",
                                                  "aviso" if acido else "bem"), texto_icone="pH"))
        else:
            linhas.append(linha_contexto("", "#F7EDE6", "#A34D32", "Acidez do solo", "Sem análise de solo",
                                         etiqueta("Dados insuficientes"), texto_icone="pH"))
        com_sintomas = [d for d in r.diagnoses if d.get("desordem_nao_nutricional") == "CS"]
        linhas.append(linha_contexto("inseto", "#EEF2F0", "#596A62", "Pragas e doenças",
                                     (f"{len(com_sintomas)} registo com sintomas" if len(com_sintomas) == 1 else f"{len(com_sintomas)} registos com sintomas") if r.diagnoses else "Sem diagnoses",
                                     etiqueta("A considerar", "aviso") if com_sintomas else
                                     etiqueta("Sem sinal", "bem") if r.diagnoses else etiqueta("Dados insuficientes")))
        for linha in linhas:
            self._linhas_contexto.addWidget(linha)

    def _preencher_historico(self, r: ResumoTalhao) -> None:
        self._limpar(self._linhas_historico)
        eventos = []
        for d in r.diagnoses:
            sintomas = "com sintomas" if d.get("desordem_nutricional") == "CS" else "sem sintomas"
            eventos.append((str(d.get("ano") or ""), str(d.get("ano") or "—"), f"Diagnose visual · {sintomas}"))
        for v in r.visitas:
            quando = str(v.get("dt_visita") or "")
            eventos.append((quando, _data_curta(quando),
                            f"Visita de {v.get('responsavel_registo') or '—'} · {v.get('_estado', 'QField')}"))
        if r.fotos:
            quando = max(str(f.get("timestamp") or "") for f in r.fotos)
            eventos.append((quando, _data_curta(quando), f"{len(r.fotos)} fotografias da folha"))
        eventos.sort(key=lambda e: e[0], reverse=True)
        eventos = eventos[:5]
        if not eventos:
            vazio = QLabel("Sem registos anteriores")
            vazio.setProperty("class", "suave")
            self._linhas_historico.addWidget(vazio)
        for i, (_chave, data, texto) in enumerate(eventos):
            self._linhas_historico.addWidget(item_cronologia(data, texto, ultimo=i == len(eventos) - 1))
